# AI Study Schedule Planner

## Overview

This is a Streamlit-based web application that generates intelligent day-wise study schedules based on user-provided syllabus content, timeline, and difficulty preferences. The application uses AI-powered scheduling algorithms to parse syllabus topics and create optimized study plans that adapt to individual learning preferences and time constraints.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit for rapid web application development
- **Layout**: Two-column responsive design with parameter controls and content input areas
- **User Interface**: Clean, educational-focused UI with emoji icons and intuitive form controls
- **Input Handling**: Text areas for syllabus content with flexible parsing support

### Backend Architecture
- **Core Logic**: Object-oriented design with `StudyScheduler` class handling schedule generation
- **Data Processing**: Pandas integration for structured data manipulation and schedule formatting
- **Topic Parsing**: Advanced regex-based syllabus parsing supporting multiple input formats (bullet points, numbered lists, chapters)
- **Algorithm Design**: AI-powered scheduling algorithms that consider topic difficulty, study timeline, and user preferences

### Data Processing Layer
- **Syllabus Parser**: Intelligent content extraction that handles various formatting styles including:
  - Bullet points (•, *, -, +)
  - Numbered lists (1., 1), a., a))
  - Chapter/section formats
  - Free-form text with automatic topic detection
- **Content Normalization**: Text cleaning and standardization for consistent processing
- **Topic Deduplication**: Logic to handle duplicate topics and ensure unique study items

### Study Schedule Generation
- **Adaptive Algorithms**: Mathematical models using NumPy for schedule optimization
- **Difficulty Assessment**: Topic complexity evaluation for balanced daily workloads
- **Timeline Management**: Distribution algorithms that respect user-defined study periods
- **Output Formatting**: Structured schedule generation with day-wise breakdowns

## External Dependencies

### Core Libraries
- **Streamlit**: Web application framework for the user interface
- **Pandas**: Data manipulation and schedule structuring
- **NumPy**: Mathematical operations for scheduling algorithms
- **Python Standard Library**: Regular expressions (re) and mathematical functions for text processing and calculations

### Development Dependencies
- **io**: File handling and data stream management
- **typing**: Type hints for better code maintainability and IDE support
- **math**: Mathematical utilities for scheduling calculations

### Potential Future Integrations
- Database integration for user data persistence
- Authentication system for personalized schedules
- Calendar export functionality
- Progress tracking and analytics