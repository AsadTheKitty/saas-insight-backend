import os
import re
import time
import requests
import psycopg2
from bs4 import BeautifulSoup
from datetime import datetime
from dotenv import load_dotenv
from typing import List, Dict

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/saas_db')

class SaaSDataPipeline:
    def __init__(self):
        self.conn = None
        self.cursor = None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def connect_db(self):
        self.conn = psycopg2.connect(DATABASE_URL)
        self.cursor = self.conn.cursor()

    def project_exists(self, source: str, source_id: str) -> bool:
        self.cursor.execute(
            'SELECT id FROM projects WHERE source = %s AND "sourceId" = %s',
            (source, source_id)
        )
        return self.cursor.fetchone() is not None

    def insert_project(self, project_data: Dict):
        query = """
            INSERT INTO projects (
                name, description, website, category, status,
                "foundedYear", "fundingTotal", "teamSize", "techStack",
                "estimatedARR", "estimatedMRR", "successScore", "demandScore",
                "failureReason", "keyLessons", "githubStars", "monthlyVisits",
                source, "sourceId", "createdAt", "updatedAt"
            ) VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
            )
        """
        
        self.cursor.execute(query, (
            project_data.get('name'),
            project_data.get('description'),
            project_data.get('website'),
            project_data.get('category'),
            project_data.get('status', 'active'),
            project_data.get('founded_year'),
            project_data.get('funding_total'),
            project_data.get('team_size'),
            project_data.get('tech_stack', []),
            project_data.get('estimated_arr'),
            project_data.get('estimated_mrr'),
            project_data.get('success_score', 50),
            project_data.get('demand_score', 50),
            project_data.get('failure_reason'),
            project_data.get('key_lessons', []),
            project_data.get('github_stars'),
            project_data.get('monthly_visits'),
            project_data.get('source', 'manual'),
            project_data.get('source_id')
        ))
        self.conn.commit()

    def categorize_project(self, name: str, description: str, tech: str) -> str:
        """Categorize a project based on name, description, and tech stack"""
        text = (name + ' ' + description).lower()
        
        categories = {
            'AI / Machine Learning': ['ai', 'machine', 'learning', 'ml', 'gpt', 'llm', 'neural', 'deep', 'tensorflow', 'pytorch', 'model', 'agent', 'intelligence'],
            'Developer Tools': ['dev', 'tool', 'sdk', 'cli', 'terminal', 'editor', 'ide', 'debug', 'test', 'code', 'build', 'compile'],
            'Database': ['database', 'db', 'sql', 'postgres', 'mysql', 'mongodb', 'redis', 'cassandra', 'kafka', 'query'],
            'Cloud / DevOps': ['cloud', 'devops', 'deploy', 'aws', 'azure', 'gcp', 'kubernetes', 'docker', 'terraform', 'infra', 'monitor'],
            'Design / UI': ['design', 'ui', 'ux', 'graphic', 'animation', 'render', '3d', 'canvas', 'svg', 'creative'],
            'Analytics': ['analytics', 'insight', 'report', 'dashboard', 'metrics', 'data', 'monitor', 'tracking'],
            'Security': ['security', 'pentest', 'vulnerability', 'audit', 'encrypt', 'auth', 'firewall', 'scan'],
            'Networking': ['network', 'http', 'socket', 'proxy', 'server', 'client', 'tcp', 'websocket', 'api'],
            'Mobile': ['mobile', 'android', 'ios', 'app', 'react native', 'flutter', 'swift', 'kotlin'],
            'Frontend': ['frontend', 'react', 'vue', 'angular', 'javascript', 'typescript', 'web', 'css', 'html'],
            'Backend': ['backend', 'server', 'api', 'rest', 'graphql', 'node', 'express', 'django', 'rails'],
            'Data Engineering': ['etl', 'pipeline', 'stream', 'batch', 'warehouse', 'lake', 'spark', 'hadoop', 'data'],
            'Machine Learning': ['machine', 'learning', 'ml', 'llm', 'model', 'training', 'inference', 'embedding'],
            'Open Source': ['open source', 'community', 'contrib', 'free', 'oss'],
            'Productivity': ['productivity', 'task', 'project', 'manage', 'organize', 'calendar', 'schedule'],
            'Media': ['video', 'audio', 'image', 'stream', 'player', 'editor', 'media', 'mp3', 'mp4', 'codec'],
            'Blockchain': ['blockchain', 'crypto', 'bitcoin', 'ethereum', 'web3', 'smart contract', 'defi'],
            'Scientific': ['science', 'research', 'math', 'physics', 'bio', 'chemistry', 'simulation'],
            'Gaming': ['game', 'engine', '3d', 'unity', 'godot', 'unreal', 'roguelike', 'pixel'],
        }
        
        for category, keywords in categories.items():
            for keyword in keywords:
                if keyword in text:
                    return category
        
        # Default based on tech stack
        tech_to_category = {
            'Python': 'AI / Machine Learning',
            'JavaScript': 'Frontend',
            'TypeScript': 'Frontend',
            'React': 'Frontend',
            'Vue': 'Frontend',
            'Java': 'Backend',
            'Go': 'Cloud / DevOps',
            'Rust': 'Developer Tools',
            'C#': 'Developer Tools',
            'C++': 'Developer Tools',
            'Ruby': 'Backend',
            'PHP': 'Backend',
        }
        
        return tech_to_category.get(tech, 'Open Source')

    def scrape_github_trending(self):
        print("🔄 Scraping GitHub Trending...")
        
        languages = ['python', 'javascript', 'typescript', 'go', 'rust', 'java', 'csharp']
        total_added = 0
        
        for lang in languages:
            try:
                url = f"https://github.com/trending/{lang}?since=daily"
                response = self.session.get(url, timeout=30)
                soup = BeautifulSoup(response.content, 'html.parser')
                repos = soup.find_all('article', class_='Box-row')[0:10]
                
                for repo in repos:
                    try:
                        name_elem = repo.find('h2')
                        if not name_elem:
                            continue
                        name = name_elem.text.strip().replace('\n', '').replace(' ', '')
                        
                        desc_elem = repo.find('p', class_='col-9')
                        description = desc_elem.text.strip() if desc_elem else ''
                        
                        stars_elem = repo.find('a', href=lambda x: x and '/stargazers' in x)
                        stars = 0
                        if stars_elem:
                            stars_str = stars_elem.text.strip().replace(',', '')
                            try:
                                stars = int(stars_str) if stars_str.isdigit() else 0
                            except:
                                stars = 0
                        
                        lang_elem = repo.find('span', {'itemprop': 'programmingLanguage'})
                        primary_lang = lang_elem.text.strip() if lang_elem else lang
                        
                        # Detect category
                        category = self.categorize_project(name, description, primary_lang)
                        
                        # Calculate scores
                        demand_score = min(50 + (stars // 100), 95)
                        success_score = min(40 + (stars // 200), 90)
                        
                        project_data = {
                            'name': name,
                            'description': description[:500],
                            'website': f'https://github.com/{name}',
                            'category': category,
                            'status': 'active',
                            'tech_stack': [primary_lang],
                            'github_stars': stars,
                            'demand_score': demand_score,
                            'success_score': success_score,
                            'source': 'github',
                            'source_id': name.replace('/', '-')
                        }
                        
                        if not self.project_exists('github', project_data['source_id']):
                            self.insert_project(project_data)
                            print(f"   ✅ Added: {name} ({category}) - {stars} ⭐")
                            total_added += 1
                        else:
                            # Update stars and category
                            self.cursor.execute(
                                'UPDATE projects SET "githubStars" = %s, category = %s, "updatedAt" = CURRENT_TIMESTAMP WHERE source = %s AND "sourceId" = %s',
                                (stars, category, 'github', project_data['source_id'])
                            )
                            self.conn.commit()
                            print(f"   🔄 Updated: {name} ({category}) - {stars} ⭐")
                    except Exception as e:
                        print(f"   ⚠️ Error processing repo: {e}")
                        self.conn.rollback()
                        
            except Exception as e:
                print(f"   ❌ Error scraping {lang}: {e}")

        return total_added

    def run(self):
        print("\n" + "="*60)
        print("🚀 STARTING SAAS DATA PIPELINE")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60 + "\n")
        
        self.connect_db()
        total = self.scrape_github_trending()
        self.conn.close()
        
        print("\n" + "="*60)
        print(f"✅ DATA PIPELINE COMPLETE - Added/Updated {total} projects")
        print("="*60 + "\n")

if __name__ == "__main__":
    pipeline = SaaSDataPipeline()
    pipeline.run()
