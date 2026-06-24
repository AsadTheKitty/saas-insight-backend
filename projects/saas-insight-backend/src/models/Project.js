const { DataTypes } = require('sequelize');
const { sequelize } = require('../config/database');

const Project = sequelize.define('Project', {
  id: {
    type: DataTypes.INTEGER,
    primaryKey: true,
    autoIncrement: true
  },
  name: {
    type: DataTypes.STRING(255),
    allowNull: false
  },
  description: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  website: {
    type: DataTypes.STRING(500),
    allowNull: true
  },
  category: {
    type: DataTypes.STRING(100),
    allowNull: true,
    defaultValue: 'SaaS / Software'
  },
  status: {
    type: DataTypes.ENUM('active', 'failed', 'acquired', 'bootstrapped'),
    defaultValue: 'active'
  },
  foundedYear: {
    type: DataTypes.INTEGER,
    allowNull: true
  },
  fundingTotal: {
    type: DataTypes.FLOAT,
    allowNull: true
  },
  teamSize: {
    type: DataTypes.INTEGER,
    allowNull: true
  },
  techStack: {
    type: DataTypes.ARRAY(DataTypes.STRING),
    defaultValue: []
  },
  estimatedARR: {
    type: DataTypes.FLOAT,
    allowNull: true
  },
  estimatedMRR: {
    type: DataTypes.FLOAT,
    allowNull: true
  },
  successScore: {
    type: DataTypes.INTEGER,
    allowNull: true,
    defaultValue: 50
  },
  demandScore: {
    type: DataTypes.INTEGER,
    allowNull: true,
    defaultValue: 50
  },
  failureReason: {
    type: DataTypes.TEXT,
    allowNull: true
  },
  keyLessons: {
    type: DataTypes.ARRAY(DataTypes.TEXT),
    defaultValue: []
  },
  githubStars: {
    type: DataTypes.INTEGER,
    allowNull: true,
    defaultValue: 0
  },
  monthlyVisits: {
    type: DataTypes.INTEGER,
    allowNull: true,
    defaultValue: 0
  },
  source: {
    type: DataTypes.STRING(50),
    allowNull: true
  },
  sourceId: {
    type: DataTypes.STRING(100),
    allowNull: true
  }
}, {
  tableName: 'projects',
  timestamps: true,
  createdAt: 'createdAt',
  updatedAt: 'updatedAt'
});

module.exports = { Project };
