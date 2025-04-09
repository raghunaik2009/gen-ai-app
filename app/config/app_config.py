
class AppConfig:
    #Excel Output Config
    excel_output_map = {
        "cr_number": "Change #",
        "start_date": "Start Date",
        "end_date": "End Date",
        "classification": "Classification",
        "change_owner": "Change Owner/Assignment Group",
        "assignment_group": "Assignment Group",
        "description": "Clear description of the patch/project/change",
        "probability_of_error": "AT-SPA Evaluation of probability of error during change",
        "application_impact_eval": "AT-SPA Application Impact Evaluation",
        "change_mandatory_eval": "AT-SPA Change Mandatory Evaluation",
        "testing_strategy": "What is the testing strategy to make sure we are anticipating as many issues as possible",
        "risk_of_implementation": "What are the risks of doing the patch/project/change",
        "risk_of_not_implementation": "What are the risks of NOT doing the patch/project/change",
        "possible_rollback": "Possible rollbacks",
        "affected_oes": "Possible other OEs impacted if we do or we do not do a change",
        "other_info": "… any other information that could help qualify risks and take decision",
    }