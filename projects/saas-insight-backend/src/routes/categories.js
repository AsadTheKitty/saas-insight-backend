const express = require('express');
const router = express.Router();
const { getCategories } = require('../controllers/projectController');

router.get('/', getCategories);

module.exports = router;
