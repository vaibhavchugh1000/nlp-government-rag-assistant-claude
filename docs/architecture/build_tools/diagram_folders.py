"""Which subfolder of the diagrams folder each diagram belongs to."""
_FOLDERS = {
    "current_design/structure": ["01_c4_context", "02_c4_containers", "03_components", "08_deployment"],
    "current_design/workflows": ["04_ingestion_flow", "05_pdf_page_routing", "06_query_sequence", "07_feedback_sequence"],
    "current_design/data": ["09_data_transformation", "10_database_er", "11_cross_store_links"],
    "target_design": ["12_target_containers", "13_ingestion_states", "14_followup_sequence", "15_target_er"],
    "quality_and_roadmap": ["16_test_levels", "17_evaluation_pipeline", "18_feedback_loop", "19_roadmap"],
}
PATHS = {name: f"{folder}/{name}" for folder, names in _FOLDERS.items() for name in names}
