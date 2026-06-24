const app = require('./server');
const { sequelize } = require('./config/database');

const PORT = process.env.PORT || 5000;

async function startServer() {
  try {
    await sequelize.authenticate();
    console.log('✅ Database connection established.');

    await sequelize.sync({ alter: process.env.NODE_ENV === 'development' });
    console.log('✅ Database synchronized.');

    app.listen(PORT, () => {
      console.log(`🚀 Server running on http://localhost:${PORT}`);
      console.log(`📊 API endpoints:`);
      console.log(`   GET  /api/projects`);
      console.log(`   GET  /api/projects/:id`);
      console.log(`   GET  /api/categories`);
      console.log(`   GET  /api/stats`);
      console.log(`   POST /api/projects`);
      console.log(`   PUT  /api/projects/:id`);
      console.log(`   DELETE /api/projects/:id`);
    });

  } catch (error) {
    console.error('❌ Failed to start server:', error);
    process.exit(1);
  }
}

startServer();
