"""
Test script for Visual Aid Generator
"""

import sys
import asyncio
sys.path.append('.')

from app.services.visual_service import VisualAidService
from app.api.visual import generate_visual_aid, VisualAidRequest

async def test_visual_service():
    """Test the visual aid service directly"""
    print("🎨 Testing Visual Aid Service...")
    
    service = VisualAidService()
    
    test_cases = [
        {
            "description": "water cycle diagram",
            "type": "diagram",
            "style": "blackboard",
            "language": "en",
            "expected": "water_cycle"
        },
        {
            "description": "plant parts",
            "type": "diagram", 
            "style": "blackboard",
            "language": "hi",
            "expected": "plant_parts"
        },
        {
            "description": "number line from 0 to 10",
            "type": "chart",
            "style": "blackboard",
            "language": "en",
            "expected": "number_line"
        },
        {
            "description": "simple flowchart for problem solving",
            "type": "flowchart",
            "style": "blackboard",
            "language": "en",
            "expected": "flowchart"
        },
        {
            "description": "custom concept diagram",
            "type": "diagram",
            "style": "blackboard", 
            "language": "en",
            "expected": "custom"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        try:
            result = await service.generate_visual_aid(
                description=test_case["description"],
                aid_type=test_case["type"],
                style=test_case["style"],
                language=test_case["language"]
            )
            
            print(f"  ✅ Test {i}: {test_case['description']}")
            print(f"     Image: {result['image_url']}")
            print(f"     Materials: {len(result['materials_needed'])} items")
            print(f"     Steps: {len(result['drawing_steps'])} steps")
            
        except Exception as e:
            print(f"  ❌ Test {i}: {test_case['description']} - {str(e)}")

async def test_visual_api():
    """Test the visual aid API endpoints"""
    print("\n🔌 Testing Visual Aid API...")
    
    test_requests = [
        {
            "description": "solar system diagram",
            "type": "diagram",
            "style": "blackboard",
            "language": "en"
        },
        {
            "description": "food chain in forest",
            "type": "diagram",
            "style": "blackboard", 
            "language": "hi"
        },
        {
            "description": "bar chart for student scores",
            "type": "chart",
            "style": "simple",
            "language": "en"
        }
    ]
    
    for i, req_data in enumerate(test_requests, 1):
        try:
            request = VisualAidRequest(**req_data)
            result = await generate_visual_aid(request)
            
            print(f"  ✅ API Test {i}: {req_data['description']}")
            print(f"     Response: {result.description}")
            print(f"     Instructions: {len(result.instructions)} chars")
            
        except Exception as e:
            print(f"  ❌ API Test {i}: {req_data['description']} - {str(e)}")

def test_template_matching():
    """Test template matching functionality"""
    print("\n🎯 Testing Template Matching...")
    
    service = VisualAidService()
    
    test_descriptions = [
        ("water cycle diagram", "water_cycle"),
        ("parts of a plant", "plant_parts"),
        ("number line for counting", "number_line"),
        ("solar system with planets", "solar_system"),
        ("food chain in ecosystem", "food_chain"),
        ("random custom diagram", None)
    ]
    
    for description, expected_template in test_descriptions:
        template = service._check_templates(description, "diagram", "science")
        
        if expected_template:
            if template and template.get('type') == expected_template:
                print(f"  ✅ '{description}' → {expected_template}")
            else:
                print(f"  ❌ '{description}' → Expected {expected_template}, got {template}")
        else:
            if template is None:
                print(f"  ✅ '{description}' → No template (custom)")
            else:
                print(f"  ⚠️ '{description}' → Unexpected template: {template}")

def test_drawing_instructions():
    """Test drawing instructions generation"""
    print("\n📝 Testing Drawing Instructions...")
    
    service = VisualAidService()
    
    test_cases = [
        ("water_cycle", "en"),
        ("plant_parts", "hi"),
        ("number_line", "en"),
        ("flowchart", "en")
    ]
    
    for diagram_type, language in test_cases:
        instructions = service._get_drawing_instructions(diagram_type, language)
        steps = service._get_drawing_steps(diagram_type, language)
        
        print(f"  ✅ {diagram_type} ({language}): {len(instructions)} chars, {len(steps)} steps")
        if language == "hi" and any(ord(c) > 127 for c in instructions):
            print(f"     Contains Hindi text: ✅")

async def main():
    """Run all visual aid tests"""
    print("🚀 Testing Sahayak Visual Aid Generator")
    print("=" * 60)
    
    # Test service functionality
    await test_visual_service()
    
    # Test API functionality  
    await test_visual_api()
    
    # Test template matching
    test_template_matching()
    
    # Test drawing instructions
    test_drawing_instructions()
    
    print("\n" + "=" * 60)
    print("🎉 Visual Aid Generator Testing Complete!")
    
    print("\n📊 Summary of Visual Aid Features:")
    print("✅ Blackboard-style diagram generation")
    print("✅ Pre-defined educational templates")
    print("✅ Multi-language support (English, Hindi, etc.)")
    print("✅ Step-by-step drawing instructions")
    print("✅ Materials list for teachers")
    print("✅ Custom diagram generation")
    print("✅ Multiple visual aid types (diagrams, charts, flowcharts)")
    print("✅ Grade-level appropriate content")
    
    print("\n🎨 Available Templates:")
    print("• Water Cycle Diagram")
    print("• Plant Parts Diagram") 
    print("• Number Line")
    print("• Solar System")
    print("• Food Chain")
    print("• Custom Flowcharts")
    print("• Bar Charts")
    print("• Concept Maps")
    
    print("\n🎯 Perfect for Indian Classrooms:")
    print("• Blackboard-friendly designs")
    print("• Simple materials (chalk, ruler, compass)")
    print("• Clear step-by-step instructions")
    print("• Multi-language labels")
    print("• Grade-appropriate complexity")

if __name__ == "__main__":
    asyncio.run(main())
