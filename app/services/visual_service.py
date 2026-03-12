"""
Visual Aid Generation Service
Creates simple, blackboard-friendly diagrams and charts
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import io
import base64
import os
import logging
from typing import Dict, List, Optional, Tuple, Any
from PIL import Image, ImageDraw, ImageFont
from app.core.config import settings

logger = logging.getLogger(__name__)


class VisualAidService:
    """Service for generating educational visual aids"""
    
    def __init__(self):
        """Initialize the visual aid service"""
        # Set matplotlib to use non-interactive backend
        plt.switch_backend('Agg')
        
        # Create output directory
        self.output_dir = os.path.join("app", "static", "images", "generated")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Define blackboard-style colors
        self.colors = {
            'background': '#2d3748',  # Dark slate
            'chalk_white': '#ffffff',
            'chalk_yellow': '#ffd700',
            'chalk_blue': '#87ceeb',
            'chalk_green': '#90ee90',
            'chalk_red': '#ff6b6b',
            'chalk_orange': '#ffa500'
        }
        
        # Educational diagram templates
        self.templates = self._load_templates()
    
    async def generate_visual_aid(
        self,
        description: str,
        aid_type: str = "diagram",
        style: str = "blackboard",
        language: str = "en",
        subject: Optional[str] = None,
        grade_level: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate a visual aid based on description
        
        Args:
            description: Description of what to draw
            aid_type: Type of visual aid (diagram, chart, drawing, flowchart)
            style: Style (blackboard, simple, detailed)
            language: Language for labels
            subject: Subject area
            grade_level: Target grade level
            
        Returns:
            Dictionary with image info and instructions
        """
        try:
            # Check if it's a predefined template
            template_result = self._check_templates(description, aid_type, subject)
            if template_result:
                return await self._generate_from_template(template_result, style, language)
            
            # Generate custom visual aid using AI description
            return await self._generate_custom_visual(
                description, aid_type, style, language, subject, grade_level
            )
            
        except Exception as e:
            logger.error(f"Error generating visual aid: {str(e)}")
            return self._get_fallback_visual(description, aid_type)
    
    def _check_templates(self, description: str, aid_type: str, subject: Optional[str]) -> Optional[Dict]:
        """Check if description matches a predefined template"""
        description_lower = description.lower()
        
        for template_id, template in self.templates.items():
            # Check for keyword matches
            keywords = template.get('keywords', [])
            if any(keyword in description_lower for keyword in keywords):
                return template
        
        return None
    
    async def _generate_from_template(
        self, 
        template: Dict, 
        style: str, 
        language: str
    ) -> Dict[str, Any]:
        """Generate visual aid from predefined template"""
        
        template_type = template['type']
        
        if template_type == 'water_cycle':
            return self._create_water_cycle_diagram(style, language)
        elif template_type == 'plant_parts':
            return self._create_plant_diagram(style, language)
        elif template_type == 'solar_system':
            return self._create_solar_system_diagram(style, language)
        elif template_type == 'number_line':
            return self._create_number_line(style, language)
        elif template_type == 'food_chain':
            return self._create_food_chain_diagram(style, language)
        else:
            return self._create_generic_diagram(template, style, language)
    
    def _create_water_cycle_diagram(self, style: str, language: str) -> Dict[str, Any]:
        """Create water cycle diagram"""
        fig, ax = plt.subplots(figsize=(12, 8))
        
        if style == "blackboard":
            fig.patch.set_facecolor(self.colors['background'])
            ax.set_facecolor(self.colors['background'])
        
        # Draw sun
        sun = plt.Circle((2, 7), 0.8, color=self.colors['chalk_yellow'], alpha=0.8)
        ax.add_patch(sun)
        
        # Draw clouds
        cloud1 = patches.Ellipse((6, 7), 2, 1, color=self.colors['chalk_white'], alpha=0.7)
        cloud2 = patches.Ellipse((9, 6.5), 1.5, 0.8, color=self.colors['chalk_white'], alpha=0.7)
        ax.add_patch(cloud1)
        ax.add_patch(cloud2)
        
        # Draw water body
        water = patches.Rectangle((1, 1), 8, 2, color=self.colors['chalk_blue'], alpha=0.6)
        ax.add_patch(water)
        
        # Draw mountains
        mountain = patches.Polygon([(10, 3), (11.5, 5), (13, 3)], 
                                 color=self.colors['chalk_white'], alpha=0.5)
        ax.add_patch(mountain)
        
        # Draw arrows for water cycle
        # Evaporation arrows
        for x in [3, 5, 7]:
            ax.annotate('', xy=(x, 5), xytext=(x, 3),
                       arrowprops=dict(arrowstyle='->', color=self.colors['chalk_white'], lw=2))
        
        # Precipitation arrows
        for x in [6.5, 8.5]:
            ax.annotate('', xy=(x, 3.5), xytext=(x, 6),
                       arrowprops=dict(arrowstyle='->', color=self.colors['chalk_blue'], lw=2))
        
        # Add labels
        labels = {
            'en': {
                'sun': 'Sun', 'clouds': 'Clouds', 'rain': 'Rain',
                'water': 'Water Body', 'evaporation': 'Evaporation',
                'condensation': 'Condensation', 'precipitation': 'Precipitation'
            },
            'hi': {
                'sun': 'सूर्य', 'clouds': 'बादल', 'rain': 'बारिश',
                'water': 'जल', 'evaporation': 'वाष्पीकरण',
                'condensation': 'संघनन', 'precipitation': 'वर्षा'
            }
        }
        
        lang_labels = labels.get(language, labels['en'])
        
        ax.text(2, 8, lang_labels['sun'], ha='center', va='center', 
               color=self.colors['chalk_white'], fontsize=12, weight='bold')
        ax.text(6, 8, lang_labels['clouds'], ha='center', va='center',
               color=self.colors['chalk_white'], fontsize=12, weight='bold')
        ax.text(5, 0.5, lang_labels['water'], ha='center', va='center',
               color=self.colors['chalk_white'], fontsize=12, weight='bold')
        
        ax.set_xlim(0, 14)
        ax.set_ylim(0, 9)
        ax.set_aspect('equal')
        ax.axis('off')
        
        # Save and return
        filename = f"water_cycle_{style}_{language}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight', 
                   facecolor=fig.get_facecolor(), edgecolor='none')
        plt.close()
        
        return {
            "image_url": f"/static/images/generated/{filename}",
            "description": "Water cycle diagram showing evaporation, condensation, and precipitation",
            "instructions": self._get_drawing_instructions("water_cycle", language),
            "materials_needed": ["chalk", "blackboard", "ruler", "compass"],
            "drawing_steps": self._get_drawing_steps("water_cycle", language),
            "estimated_time": "15-20 minutes",
            "grade_levels": [3, 4, 5]
        }
    
    def _create_plant_diagram(self, style: str, language: str) -> Dict[str, Any]:
        """Create plant parts diagram"""
        fig, ax = plt.subplots(figsize=(10, 12))
        
        if style == "blackboard":
            fig.patch.set_facecolor(self.colors['background'])
            ax.set_facecolor(self.colors['background'])
        
        # Draw plant parts
        # Roots
        root_x = [5, 4.5, 5.5, 4, 6, 4.2, 5.8]
        root_y = [3, 2, 2, 1.5, 1.5, 1, 1]
        for i in range(len(root_x)):
            ax.plot([5, root_x[i]], [3, root_y[i]], 
                   color=self.colors['chalk_orange'], linewidth=3)
        
        # Stem
        ax.plot([5, 5], [3, 8], color=self.colors['chalk_green'], linewidth=6)
        
        # Leaves
        leaf1 = patches.Ellipse((3.5, 6), 1.5, 0.8, angle=45, 
                               color=self.colors['chalk_green'], alpha=0.7)
        leaf2 = patches.Ellipse((6.5, 7), 1.5, 0.8, angle=-45,
                               color=self.colors['chalk_green'], alpha=0.7)
        ax.add_patch(leaf1)
        ax.add_patch(leaf2)
        
        # Flower
        petals = []
        for angle in np.linspace(0, 2*np.pi, 6, endpoint=False):
            x = 5 + 0.5 * np.cos(angle)
            y = 9 + 0.5 * np.sin(angle)
            petal = plt.Circle((x, y), 0.3, color=self.colors['chalk_red'], alpha=0.8)
            ax.add_patch(petal)
        
        # Flower center
        center = plt.Circle((5, 9), 0.2, color=self.colors['chalk_yellow'])
        ax.add_patch(center)
        
        # Labels
        labels = {
            'en': {'flower': 'Flower', 'leaf': 'Leaf', 'stem': 'Stem', 'roots': 'Roots'},
            'hi': {'flower': 'फूल', 'leaf': 'पत्ता', 'stem': 'तना', 'roots': 'जड़ें'}
        }
        
        lang_labels = labels.get(language, labels['en'])
        
        ax.text(5, 10, lang_labels['flower'], ha='center', va='center',
               color=self.colors['chalk_white'], fontsize=12, weight='bold')
        ax.text(3, 6, lang_labels['leaf'], ha='center', va='center',
               color=self.colors['chalk_white'], fontsize=12, weight='bold')
        ax.text(6.5, 5.5, lang_labels['stem'], ha='center', va='center',
               color=self.colors['chalk_white'], fontsize=12, weight='bold')
        ax.text(5, 0.5, lang_labels['roots'], ha='center', va='center',
               color=self.colors['chalk_white'], fontsize=12, weight='bold')
        
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 11)
        ax.set_aspect('equal')
        ax.axis('off')
        
        filename = f"plant_parts_{style}_{language}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight',
                   facecolor=fig.get_facecolor(), edgecolor='none')
        plt.close()
        
        return {
            "image_url": f"/static/images/generated/{filename}",
            "description": "Plant parts diagram showing roots, stem, leaves, and flower",
            "instructions": self._get_drawing_instructions("plant_parts", language),
            "materials_needed": ["chalk", "blackboard", "ruler"],
            "drawing_steps": self._get_drawing_steps("plant_parts", language),
            "estimated_time": "10-15 minutes",
            "grade_levels": [1, 2, 3, 4]
        }
    
    def _load_templates(self) -> Dict[str, Dict]:
        """Load predefined visual aid templates"""
        return {
            'water_cycle': {
                'type': 'water_cycle',
                'keywords': ['water cycle', 'evaporation', 'condensation', 'precipitation', 'rain'],
                'subjects': ['science'],
                'grade_levels': [3, 4, 5]
            },
            'plant_parts': {
                'type': 'plant_parts',
                'keywords': ['plant', 'roots', 'stem', 'leaves', 'flower', 'parts of plant'],
                'subjects': ['science'],
                'grade_levels': [1, 2, 3, 4]
            },
            'solar_system': {
                'type': 'solar_system',
                'keywords': ['solar system', 'planets', 'sun', 'moon', 'space'],
                'subjects': ['science'],
                'grade_levels': [4, 5, 6]
            },
            'number_line': {
                'type': 'number_line',
                'keywords': ['number line', 'numbers', 'counting', 'addition', 'subtraction'],
                'subjects': ['mathematics'],
                'grade_levels': [1, 2, 3]
            },
            'food_chain': {
                'type': 'food_chain',
                'keywords': ['food chain', 'animals', 'plants', 'ecosystem', 'predator', 'prey'],
                'subjects': ['science'],
                'grade_levels': [3, 4, 5]
            }
        }

    def _create_number_line(self, style: str, language: str) -> Dict[str, Any]:
        """Create number line diagram"""
        fig, ax = plt.subplots(figsize=(12, 4))

        if style == "blackboard":
            fig.patch.set_facecolor(self.colors['background'])
            ax.set_facecolor(self.colors['background'])

        # Draw number line
        ax.plot([0, 10], [2, 2], color=self.colors['chalk_white'], linewidth=4)

        # Add tick marks and numbers
        for i in range(11):
            ax.plot([i, i], [1.8, 2.2], color=self.colors['chalk_white'], linewidth=2)
            ax.text(i, 1.5, str(i), ha='center', va='center',
                   color=self.colors['chalk_white'], fontsize=14, weight='bold')

        # Add arrows
        ax.annotate('', xy=(10.2, 2), xytext=(9.8, 2),
                   arrowprops=dict(arrowstyle='->', color=self.colors['chalk_white'], lw=3))

        # Add title
        title = "Number Line" if language == "en" else "संख्या रेखा"
        ax.text(5, 3, title, ha='center', va='center',
               color=self.colors['chalk_yellow'], fontsize=16, weight='bold')

        ax.set_xlim(-0.5, 10.5)
        ax.set_ylim(1, 3.5)
        ax.axis('off')

        filename = f"number_line_{style}_{language}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight',
                   facecolor=fig.get_facecolor(), edgecolor='none')
        plt.close()

        return {
            "image_url": f"/static/images/generated/{filename}",
            "description": "Number line from 0 to 10 for basic counting and arithmetic",
            "instructions": self._get_drawing_instructions("number_line", language),
            "materials_needed": ["chalk", "blackboard", "ruler"],
            "drawing_steps": self._get_drawing_steps("number_line", language),
            "estimated_time": "5-10 minutes",
            "grade_levels": [1, 2, 3]
        }

    async def _generate_custom_visual(
        self,
        description: str,
        aid_type: str,
        style: str,
        language: str,
        subject: Optional[str],
        grade_level: Optional[int]
    ) -> Dict[str, Any]:
        """Generate custom visual aid using AI"""

        # For now, create a simple text-based diagram
        # This can be enhanced with AI-generated SVG or more complex diagrams

        if aid_type == "flowchart":
            return self._create_simple_flowchart(description, style, language)
        elif aid_type == "chart":
            return self._create_simple_chart(description, style, language)
        else:
            return self._create_simple_diagram(description, style, language)

    def _create_simple_flowchart(self, description: str, style: str, language: str) -> Dict[str, Any]:
        """Create a simple flowchart"""
        fig, ax = plt.subplots(figsize=(10, 8))

        if style == "blackboard":
            fig.patch.set_facecolor(self.colors['background'])
            ax.set_facecolor(self.colors['background'])

        # Simple 3-step flowchart
        boxes = [
            {"xy": (5, 7), "text": "Start", "color": self.colors['chalk_green']},
            {"xy": (5, 5), "text": "Process", "color": self.colors['chalk_blue']},
            {"xy": (5, 3), "text": "End", "color": self.colors['chalk_red']}
        ]

        for box in boxes:
            rect = patches.Rectangle((box["xy"][0]-1, box["xy"][1]-0.5), 2, 1,
                                   facecolor=box["color"], alpha=0.7, edgecolor=self.colors['chalk_white'])
            ax.add_patch(rect)
            ax.text(box["xy"][0], box["xy"][1], box["text"], ha='center', va='center',
                   color=self.colors['chalk_white'], fontsize=12, weight='bold')

        # Add arrows
        ax.annotate('', xy=(5, 6.4), xytext=(5, 6.6),
                   arrowprops=dict(arrowstyle='->', color=self.colors['chalk_white'], lw=2))
        ax.annotate('', xy=(5, 4.4), xytext=(5, 4.6),
                   arrowprops=dict(arrowstyle='->', color=self.colors['chalk_white'], lw=2))

        ax.set_xlim(2, 8)
        ax.set_ylim(2, 8)
        ax.axis('off')

        filename = f"flowchart_{style}_{language}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight',
                   facecolor=fig.get_facecolor(), edgecolor='none')
        plt.close()

        return {
            "image_url": f"/static/images/generated/{filename}",
            "description": f"Simple flowchart for: {description}",
            "instructions": self._get_drawing_instructions("flowchart", language),
            "materials_needed": ["chalk", "blackboard", "ruler"],
            "drawing_steps": self._get_drawing_steps("flowchart", language),
            "estimated_time": "10-15 minutes",
            "grade_levels": [4, 5, 6]
        }

    def _create_simple_chart(self, description: str, style: str, language: str) -> Dict[str, Any]:
        """Create a simple chart"""
        fig, ax = plt.subplots(figsize=(10, 6))

        if style == "blackboard":
            fig.patch.set_facecolor(self.colors['background'])
            ax.set_facecolor(self.colors['background'])

        # Sample bar chart
        categories = ['A', 'B', 'C', 'D']
        values = [3, 7, 2, 5]

        bars = ax.bar(categories, values, color=[
            self.colors['chalk_blue'], self.colors['chalk_green'],
            self.colors['chalk_red'], self.colors['chalk_yellow']
        ], alpha=0.7)

        ax.set_title("Sample Chart", color=self.colors['chalk_white'], fontsize=16, weight='bold')
        ax.set_xlabel("Categories", color=self.colors['chalk_white'], fontsize=12)
        ax.set_ylabel("Values", color=self.colors['chalk_white'], fontsize=12)

        # Customize appearance for blackboard style
        if style == "blackboard":
            ax.tick_params(colors=self.colors['chalk_white'])
            ax.spines['bottom'].set_color(self.colors['chalk_white'])
            ax.spines['left'].set_color(self.colors['chalk_white'])
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

        filename = f"chart_{style}_{language}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight',
                   facecolor=fig.get_facecolor(), edgecolor='none')
        plt.close()

        return {
            "image_url": f"/static/images/generated/{filename}",
            "description": f"Simple chart for: {description}",
            "instructions": self._get_drawing_instructions("chart", language),
            "materials_needed": ["chalk", "blackboard", "ruler"],
            "drawing_steps": self._get_drawing_steps("chart", language),
            "estimated_time": "10-15 minutes",
            "grade_levels": [3, 4, 5]
        }

    def _create_simple_diagram(self, description: str, style: str, language: str) -> Dict[str, Any]:
        """Create a simple generic diagram"""
        fig, ax = plt.subplots(figsize=(10, 8))

        if style == "blackboard":
            fig.patch.set_facecolor(self.colors['background'])
            ax.set_facecolor(self.colors['background'])

        # Create a simple concept map
        center = plt.Circle((5, 4), 1, color=self.colors['chalk_yellow'], alpha=0.7)
        ax.add_patch(center)
        ax.text(5, 4, "Main\nConcept", ha='center', va='center',
               color=self.colors['chalk_white'], fontsize=12, weight='bold')

        # Add surrounding concepts
        concepts = [
            {"pos": (2, 6), "text": "Idea 1"},
            {"pos": (8, 6), "text": "Idea 2"},
            {"pos": (2, 2), "text": "Idea 3"},
            {"pos": (8, 2), "text": "Idea 4"}
        ]

        for concept in concepts:
            circle = plt.Circle(concept["pos"], 0.8, color=self.colors['chalk_blue'], alpha=0.7)
            ax.add_patch(circle)
            ax.text(concept["pos"][0], concept["pos"][1], concept["text"],
                   ha='center', va='center', color=self.colors['chalk_white'],
                   fontsize=10, weight='bold')

            # Draw connecting lines
            ax.plot([5, concept["pos"][0]], [4, concept["pos"][1]],
                   color=self.colors['chalk_white'], linewidth=2, alpha=0.7)

        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8)
        ax.set_aspect('equal')
        ax.axis('off')

        filename = f"diagram_{style}_{language}.png"
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight',
                   facecolor=fig.get_facecolor(), edgecolor='none')
        plt.close()

        return {
            "image_url": f"/static/images/generated/{filename}",
            "description": f"Concept diagram for: {description}",
            "instructions": self._get_drawing_instructions("diagram", language),
            "materials_needed": ["chalk", "blackboard", "compass"],
            "drawing_steps": self._get_drawing_steps("diagram", language),
            "estimated_time": "15-20 minutes",
            "grade_levels": [4, 5, 6]
        }

    def _get_drawing_instructions(self, diagram_type: str, language: str) -> str:
        """Get step-by-step drawing instructions"""
        instructions = {
            "en": {
                "water_cycle": "Draw the water cycle step by step: 1) Start with a large circle for the sun in the upper left, 2) Draw wavy lines for clouds, 3) Add a rectangle for water body at bottom, 4) Draw arrows showing evaporation going up and precipitation coming down, 5) Label each part clearly.",
                "plant_parts": "Draw a plant diagram: 1) Start with roots at the bottom using branching lines, 2) Draw a straight vertical line for the stem, 3) Add oval shapes for leaves on both sides, 4) Draw a flower at the top with petals, 5) Label each part.",
                "number_line": "Draw a number line: 1) Draw a horizontal line across the board, 2) Mark equal intervals with small vertical lines, 3) Write numbers 0-10 below each mark, 4) Add an arrow at the right end, 5) Write title above.",
                "flowchart": "Draw a flowchart: 1) Draw rectangular boxes for each step, 2) Connect boxes with arrows showing flow, 3) Use different shapes for start/end (ovals) and decisions (diamonds), 4) Label each box clearly.",
                "chart": "Draw a bar chart: 1) Draw horizontal and vertical axes, 2) Mark equal intervals on both axes, 3) Draw rectangular bars for each category, 4) Label axes and add title, 5) Use different colors if possible.",
                "diagram": "Draw a concept diagram: 1) Start with main concept in center circle, 2) Draw smaller circles around it for related ideas, 3) Connect with straight lines, 4) Label each circle clearly, 5) Use colors to group related concepts."
            },
            "hi": {
                "water_cycle": "जल चक्र चित्र बनाएं: 1) ऊपर बाईं ओर सूर्य के लिए एक बड़ा वृत्त बनाएं, 2) बादलों के लिए लहराती रेखाएं बनाएं, 3) नीचे पानी के लिए आयत बनाएं, 4) वाष्पीकरण और वर्षा के लिए तीर बनाएं, 5) हर भाग को स्पष्ट रूप से लेबल करें।",
                "plant_parts": "पौधे का चित्र बनाएं: 1) नीचे जड़ों से शुरू करें, 2) तने के लिए सीधी रेखा बनाएं, 3) पत्तियों के लिए अंडाकार आकार जोड़ें, 4) ऊपर फूल बनाएं, 5) हर भाग को लेबल करें।",
                "number_line": "संख्या रेखा बनाएं: 1) एक क्षैतिज रेखा खींचें, 2) समान अंतराल पर निशान लगाएं, 3) 0-10 तक संख्याएं लिखें, 4) दाईं ओर तीर लगाएं, 5) ऊपर शीर्षक लिखें।",
                "flowchart": "प्रवाह चार्ट बनाएं: 1) हर चरण के लिए आयताकार बॉक्स बनाएं, 2) बॉक्स को तीरों से जोड़ें, 3) शुरुआत/अंत के लिए अलग आकार का उपयोग करें, 4) हर बॉक्स को स्पष्ट रूप से लेबल करें।"
            }
        }

        return instructions.get(language, instructions["en"]).get(diagram_type, "Follow the visual guide to recreate this diagram on the blackboard.")

    def _get_drawing_steps(self, diagram_type: str, language: str) -> List[str]:
        """Get detailed drawing steps"""
        steps = {
            "en": {
                "water_cycle": [
                    "Draw sun in upper left corner",
                    "Add clouds in the sky",
                    "Draw water body at bottom",
                    "Add upward arrows for evaporation",
                    "Add downward arrows for rain",
                    "Label all parts clearly"
                ],
                "plant_parts": [
                    "Draw branching roots at bottom",
                    "Add vertical stem line",
                    "Draw leaves on both sides",
                    "Add flower at the top",
                    "Label each part"
                ],
                "number_line": [
                    "Draw horizontal line",
                    "Mark equal intervals",
                    "Write numbers 0-10",
                    "Add arrow at right end",
                    "Write title above"
                ],
                "flowchart": [
                    "Draw start box (oval shape)",
                    "Add process boxes (rectangles)",
                    "Draw decision diamonds if needed",
                    "Connect with arrows",
                    "Add end box (oval shape)"
                ],
                "chart": [
                    "Draw horizontal axis",
                    "Draw vertical axis",
                    "Mark intervals on both axes",
                    "Draw bars for each category",
                    "Add labels and title"
                ],
                "diagram": [
                    "Draw main concept circle in center",
                    "Add related concept circles around it",
                    "Connect with straight lines",
                    "Label each circle",
                    "Use colors to group ideas"
                ]
            },
            "hi": {
                "water_cycle": [
                    "ऊपर बाईं ओर सूर्य बनाएं",
                    "आकाश में बादल जोड़ें",
                    "नीचे जल निकाय बनाएं",
                    "वाष्पीकरण के लिए ऊपर की ओर तीर जोड़ें",
                    "बारिश के लिए नीचे की ओर तीर जोड़ें",
                    "सभी भागों को स्पष्ट रूप से लेबल करें"
                ],
                "plant_parts": [
                    "नीचे शाखाओं वाली जड़ें बनाएं",
                    "ऊर्ध्वाधर तना रेखा जोड़ें",
                    "दोनों तरफ पत्तियां बनाएं",
                    "ऊपर फूल जोड़ें",
                    "हर भाग को लेबल करें"
                ]
            }
        }

        return steps.get(language, steps["en"]).get(diagram_type, ["Follow the visual guide", "Recreate step by step", "Label all parts"])

    def _get_fallback_visual(self, description: str, aid_type: str) -> Dict[str, Any]:
        """Provide fallback visual when generation fails"""
        return {
            "image_url": "/static/images/placeholder_diagram.png",
            "description": f"Visual aid for: {description}",
            "instructions": "This is a placeholder. Please create the diagram manually following the description.",
            "materials_needed": ["chalk", "blackboard", "ruler"],
            "drawing_steps": [
                "Read the description carefully",
                "Plan the layout on paper first",
                "Draw the main elements",
                "Add details and labels",
                "Review and improve"
            ],
            "estimated_time": "15-20 minutes",
            "note": "Visual generation failed. Manual creation recommended."
        }
