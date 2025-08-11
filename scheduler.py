import pandas as pd
import re
import numpy as np
from typing import List, Dict, Tuple
import math

class StudyScheduler:
    def __init__(self):
        self.topics = []
        self.unique_topics = []
        
    def parse_syllabus(self, syllabus_content: str) -> List[str]:
        """
        Parse syllabus content and extract individual topics.
        Handles various formats like bullet points, numbered lists, chapters, etc.
        """
        if not syllabus_content or not syllabus_content.strip():
            return []
        
        # Normalize line endings and split into lines
        lines = syllabus_content.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        
        topics = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Remove common prefixes and clean up
            # Handle bullet points (•, *, -, +)
            line = re.sub(r'^[\s]*[•\*\-\+]\s*', '', line)
            
            # Handle numbered lists (1., 1), a., a), etc.)
            line = re.sub(r'^[\s]*\d+[\.\)]\s*', '', line)
            line = re.sub(r'^[\s]*[a-zA-Z][\.\)]\s*', '', line)
            
            # Handle chapter/section formats
            line = re.sub(r'^[\s]*Chapter\s*\d+[\:\-\s]*', '', line, flags=re.IGNORECASE)
            line = re.sub(r'^[\s]*Section\s*\d+[\:\-\s]*', '', line, flags=re.IGNORECASE)
            line = re.sub(r'^[\s]*Unit\s*\d+[\:\-\s]*', '', line, flags=re.IGNORECASE)
            
            # Clean up extra whitespace
            line = re.sub(r'\s+', ' ', line).strip()
            
            if line and len(line) > 2:  # Ignore very short entries
                topics.append(line)
        
        # If no topics found with above parsing, try splitting by common separators
        if not topics:
            # Try splitting by semicolons, commas (if they seem to separate topics)
            content = syllabus_content.strip()
            if ';' in content:
                potential_topics = [t.strip() for t in content.split(';')]
                topics = [t for t in potential_topics if t and len(t) > 2]
            elif ',' in content and len(content.split(',')) <= 20:  # Avoid splitting sentences
                potential_topics = [t.strip() for t in content.split(',')]
                topics = [t for t in potential_topics if t and len(t) > 10]  # Longer topics for comma separation
        
        # Remove duplicates while preserving order
        unique_topics = []
        seen = set()
        for topic in topics:
            topic_lower = topic.lower()
            if topic_lower not in seen:
                unique_topics.append(topic)
                seen.add(topic_lower)
        
        self.topics = topics
        self.unique_topics = unique_topics
        return unique_topics
    
    def calculate_topic_weights(self, topics: List[str], difficulty_level: str) -> Dict[str, float]:
        """
        Calculate weights for each topic based on difficulty level and topic complexity.
        """
        weights = {}
        
        # Base weight multipliers based on difficulty
        difficulty_multipliers = {
            'Easy': {'base': 0.8, 'complexity_factor': 0.1},
            'Medium': {'base': 1.0, 'complexity_factor': 0.2},
            'Hard': {'base': 1.2, 'complexity_factor': 0.3}
        }
        
        multiplier = difficulty_multipliers[difficulty_level]
        
        for topic in topics:
            # Calculate complexity score based on topic characteristics
            complexity_score = 1.0
            
            # Longer topics might need more time
            if len(topic) > 50:
                complexity_score += 0.2
            elif len(topic) > 100:
                complexity_score += 0.4
            
            # Topics with certain keywords might be more complex
            complex_keywords = [
                'advanced', 'complex', 'analysis', 'theory', 'algorithms', 'calculus',
                'statistics', 'probability', 'quantum', 'molecular', 'differential',
                'integration', 'synthesis', 'optimization', 'machine learning', 'neural'
            ]
            
            for keyword in complex_keywords:
                if keyword.lower() in topic.lower():
                    complexity_score += 0.3
                    break
            
            # Calculate final weight
            final_weight = multiplier['base'] + (complexity_score * multiplier['complexity_factor'])
            weights[topic] = max(final_weight, 0.5)  # Minimum weight of 0.5
        
        return weights
    
    def distribute_topics(self, topics: List[str], weights: Dict[str, float], days_available: int) -> List[Tuple[int, List[str]]]:
        """
        Distribute topics across available days based on their weights.
        """
        if not topics or days_available <= 0:
            return []
        
        # Calculate total weight
        total_weight = sum(weights.values())
        
        # Calculate how much weight each day should handle
        weight_per_day = total_weight / days_available
        
        # Distribute topics
        daily_schedule = []
        current_day = 1
        current_day_topics = []
        current_day_weight = 0
        
        # Sort topics by weight (heaviest first) for better distribution
        sorted_topics = sorted(topics, key=lambda x: weights[x], reverse=True)
        
        for topic in sorted_topics:
            topic_weight = weights[topic]
            
            # Check if adding this topic would exceed the day's capacity
            if (current_day_weight + topic_weight > weight_per_day * 1.3 and 
                current_day_topics and current_day < days_available):
                
                # Start a new day
                daily_schedule.append((current_day, current_day_topics.copy()))
                current_day += 1
                current_day_topics = [topic]
                current_day_weight = topic_weight
            else:
                # Add to current day
                current_day_topics.append(topic)
                current_day_weight += topic_weight
        
        # Add the last day if it has topics
        if current_day_topics:
            daily_schedule.append((current_day, current_day_topics))
        
        # If we have more days available, distribute remaining days for review
        if current_day < days_available:
            remaining_days = days_available - current_day
            
            # Add review days
            all_topics_for_review = topics.copy()
            topics_per_review_day = max(1, len(all_topics_for_review) // max(1, remaining_days))
            
            for i in range(remaining_days):
                review_day = current_day + 1 + i
                start_idx = i * topics_per_review_day
                end_idx = start_idx + topics_per_review_day
                
                if start_idx < len(all_topics_for_review):
                    review_topics = all_topics_for_review[start_idx:end_idx]
                    if review_topics:
                        review_topics_formatted = [f"Review: {topic}" for topic in review_topics]
                        daily_schedule.append((review_day, review_topics_formatted))
        
        return daily_schedule
    
    def create_schedule(self, syllabus_content: str, days_available: int, difficulty_level: str) -> pd.DataFrame:
        """
        Create a complete study schedule as a DataFrame.
        """
        try:
            # Parse topics from syllabus
            topics = self.parse_syllabus(syllabus_content)
            
            if not topics:
                return pd.DataFrame(columns=['Day', 'Topics to Study'])
            
            # Calculate topic weights
            weights = self.calculate_topic_weights(topics, difficulty_level)
            
            # Distribute topics across days
            daily_schedule = self.distribute_topics(topics, weights, days_available)
            
            if not daily_schedule:
                return pd.DataFrame(columns=['Day', 'Topics to Study'])
            
            # Create DataFrame
            schedule_data = []
            for day, day_topics in daily_schedule:
                topics_str = ' • '.join(day_topics)
                schedule_data.append({
                    'Day': f"Day {day}",
                    'Topics to Study': topics_str
                })
            
            return pd.DataFrame(schedule_data)
            
        except Exception as e:
            print(f"Error creating schedule: {str(e)}")
            return pd.DataFrame(columns=['Day', 'Topics to Study'])
    
    def get_unique_topics(self) -> List[str]:
        """Return the list of unique topics parsed from the syllabus."""
        return self.unique_topics
    
    def get_study_tips(self, difficulty_level: str) -> List[str]:
        """
        Get study tips based on difficulty level.
        """
        tips = {
            'Easy': [
                "📖 Focus on understanding key concepts rather than memorizing details",
                "⏰ Spend 1-2 hours per day reviewing the scheduled topics",
                "📝 Create simple notes and summaries for quick revision",
                "🔄 Review previous topics every few days to reinforce learning"
            ],
            'Medium': [
                "📚 Dedicate 2-3 hours daily for focused study sessions",
                "🎯 Practice problems and exercises for each topic",
                "📊 Create detailed notes and mind maps for complex topics",
                "👥 Consider group study or discussion sessions",
                "⚡ Take short breaks every 45-60 minutes during study"
            ],
            'Hard': [
                "🔥 Allocate 3-4 hours daily for intensive study sessions",
                "💪 Practice multiple problem sets and past papers",
                "📖 Read additional reference materials for deeper understanding",
                "🧠 Use active recall and spaced repetition techniques",
                "📅 Start each day by reviewing the previous day's topics",
                "🎯 Focus extra time on topics you find most challenging"
            ]
        }
        
        return tips.get(difficulty_level, tips['Medium'])
