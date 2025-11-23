import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class AlignmentEngine:
    """
    Ensures daily actions align with long-term vision.
    """

    @staticmethod
    def detect_orphans(projects: List[Dict], objectives: List[Dict]) -> List[Dict]:
        """
        Identify projects that are not linked to any Quarterly Objective.
        """
        orphans = []
        objective_ids = {obj["id"] for obj in objectives}
        
        for project in projects:
            # Check 'Objective' relation property
            relations = []
            if "Objective" in project.get("properties", {}):
                relations = project["properties"]["Objective"].get("relation", [])
            
            is_linked = False
            for rel in relations:
                if rel["id"] in objective_ids:
                    is_linked = True
                    break
            
            if not is_linked:
                orphans.append(project)
                
        return orphans

    @staticmethod
    def generate_quarterly_review(completed_projects: List[Dict], financial_summary: Dict) -> str:
        """
        Generates a text summary for the Quarterly Review.
        """
        review = "# Quarterly Review\n\n"
        
        review += "## Completed Projects\n"
        if not completed_projects:
            review += "No projects completed this quarter.\n"
        else:
            for p in completed_projects:
                title = "Untitled"
                if "Name" in p["properties"]:
                    title_list = p["properties"]["Name"].get("title", [])
                    if title_list:
                        title = title_list[0].get("text", {}).get("content", "Untitled")
                review += f"- {title}\n"
        
        review += "\n## Financial Health\n"
        review += f"- Burn Rate: ${financial_summary.get('burn_rate', 0):.2f}/mo\n"
        review += f"- Runway: {financial_summary.get('runway', 0):.1f} months\n"
        
        return review
