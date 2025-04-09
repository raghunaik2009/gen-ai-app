
from typing import Dict
#from langchain.prompts import PromptTemplate, FewShotPromptTemplate
from langchain_core.prompts import PromptTemplate, FewShotPromptTemplate
from config.settings import Settings
from utils.custom_exceptions import BackendException

class CRPromptBuilder:
    def __init__(self) -> None:
        self.examples = [{"input_text": "Rilascio DevOps BFF MyCare per recepire le modifiche introdotte in specifici servizi host su mainframe",
                          "input_category": "Application"},
                          {"input_text": "SRM - Penthao  aggiornamento report  con aggiunta di nuove colonne",
                          "input_category": "Application"},
                          {"input_text": "FASTData - aggiunta indici su MongoDB",
                          "input_category": "Application"},
                          {"input_text": "AzItaly IDP - add SAML configuration with service provider Workhera- application prenotazione scrivania",
                          "input_category": "Infrastructure"},
                          {"input_text": "[Cloudification] Life - Switch AIS + Unifondi",
                          "input_category": "Infrastructure"},
                          {"input_text":"Update ingress controller of production EKS cluster ",
                           "input_category":"Infrastructure"}]
        self.prompt_templates = self.__initialize_prompt_templates()
         
        
    # def __old_promptinitialize_prompt_templates(self):

    #     description_template = PromptTemplate(input_variables=["short_description", "justification"],
    #                    template = "Using the short description '{short_description}' and justification '{justification}' sections of this change request, provide a clear and concise summary of this change's purpose and objectives in a brief 1 sentence.")
        
    #     probability_error_template = PromptTemplate(input_variables=["risk_statement"],
    #                                                 template="From the risk statement '{risk_statement}', briefly evaluate the likelihood of errors during this change, focusing on complexity and noted challenges (limit to 1 sentence).")
        
    #     application_impact_evaluation_template = PromptTemplate(input_variables=["backout_plan", "impact_statement"],
    #                                                 template= "Based on the backout plan '{backout_plan}' and impact statement '{impact_statement}' to concisely assess the application's potential impact, detailing direct and indirect effects on system stability and business functions (1 sentence).")
        
    #     change_mandetory_evaluation_template = PromptTemplate(input_variables=["justification", "impact_statement"],
    #                                                 template= "Based on the justification '{justification}' and impact statement '{impact_statement}',' provide a brief evaluation of why this change is essential or mandatory, focusing on compliance, business, or operational needs in 1 sentence.")
        
    #     testing_strategy_template = PromptTemplate(input_variables=["pre_implementation_tests"],
    #                                                 template= "Using pre implementation tests '{pre_implementation_tests}' section of this change request, suggest a concise testing strategy to catch potential issues, including recommended test types and validation steps (1-2 sentences).")
        
    #     risk_cr_implementation_template = PromptTemplate(input_variables=["risk_statement", "impact_statement"],
    #                                                 template= "From the risk statement '{risk_statement}' and impact statement '{impact_statement}', identify and describe the primary risks of implementing this change, summarizing operational, security, or performance concerns in 1 sentence.")
        
    #     risk_cr_not_implementation_template = PromptTemplate(input_variables=["justification", "impact_statement"],
    #                                                 template= "Using justification '{justification}' and impact statement '{impact_statement}', briefly describe the key risks if this change is not implemented, focusing on vulnerabilities, compliance issues, or business impacts (limit to 1 sentence).")
        
    #     possible_rollback_template = PromptTemplate(input_variables=["backout_plan"],
    #                                                 template= "Using the information in the backout plan '{backout_plan}', describe the key rollback options and procedures available in the event of issues, in a concise 1-2 sentence outline.")
        
    #     affected_oes_template = PromptTemplate(input_variables=["affected_oes"],
    #                                                 template= "Based on the affected OEs '{affected_oes}', summarize the main operational entities impacted by either implementing or not implementing this change. If many OEs are involved, provide a high-level summary indicating the groups or types of entities affected, instead of listing each one individually (E.g. 'many OEs')")
        
    #     other_info_template = PromptTemplate(input_variables=["short_description", "justification", "risk_statement", "backout_plan", "impact_statement"],
    #                                                 template= "Considering all the information in the change request including short description '{short_description}', justification '{justification}', risk statement '{risk_statement}', backout plan '{backout_plan}' and impact statement '{impact_statement}', sections to provide any additional insights or considerations that could assist in risk assessment and decision-making, keeping the summary to 2-3 sentences.")
    #     fewshot_example_prompt = PromptTemplate(input_variables=["input_text", "input_category"],
    #                                             template="Text: {input_text}\nCategory: {input_category}\n")
        
    #     proposed_category_prompt = FewShotPromptTemplate(examples=self.examples, example_prompt=fewshot_example_prompt, suffix="Text: {input_text}\nCategory: ", input_variables=["input_text"])
        
    #     return {Settings.DESCRIPTION: description_template,
    #             Settings.PROBABILITY_ERROR: probability_error_template,
    #             Settings.APPLICATION_IMPACT: application_impact_evaluation_template,
    #             Settings.CHANGE_MANDETORY: change_mandetory_evaluation_template,
    #             Settings.TEST_STRATEGY: testing_strategy_template,
    #             Settings.RISK_IMPLEMENTATION: risk_cr_implementation_template,
    #             Settings.RISK_NOT_IMPLEMENTATION: risk_cr_not_implementation_template,
    #             Settings.POSSIBLE_ROLLBACK: possible_rollback_template,
    #             Settings.AFFECTED_OE: affected_oes_template,
    #             Settings.OTHER_INFO: other_info_template,
    #             Settings.PROPOSED_CATEGORY: proposed_category_prompt
    #             }

    def __initialize_prompt_templates(self):
        try:
            description_template = PromptTemplate(input_variables=["short_description", "justification"],
                                                        template = "Using the short description '{short_description}' and justification '{justification}' sections, provide a concise summary of the change's purpose and objectives in a single sentence.")
            
            probability_error_template = PromptTemplate(input_variables=["risk_statement"],
                                                        template="From the risk statement '{risk_statement}', briefly evaluate the likelihood of errors in one sentence.")
            
            application_impact_evaluation_template = PromptTemplate(input_variables=["backout_plan", "impact_statement"],
                                                        template= "Review the backout plan '{backout_plan}' and impact statement '{impact_statement}' to assess the potential impact on system stability and business functions, and summarize it in one sentence.")
            
            change_mandetory_evaluation_template = PromptTemplate(input_variables=["justification"],
                                                        template= "Based on the justification '{justification}', explain why this change is essential or mandatory in one sentence.")

            testing_strategy_template = PromptTemplate(input_variables=["pre_implementation_tests"],
                                                        template= "Suggest a testing strategy using pre implementation tests '{pre_implementation_tests}', including recommended test types and validation steps, in one sentence.")
            
            risk_cr_implementation_template = PromptTemplate(input_variables=["risk_statement", "impact_statement"],
                                                        template= "Summarize the primary risks of this change from the risk statement '{risk_statement}' and impact statement '{impact_statement}', in one sentence.")
            
            risk_cr_not_implementation_template = PromptTemplate(input_variables=["justification", "impact_statement"],
                                                        template="Using justification '{justification}' and impact statement '{impact_statement}', describe the risks if this change is not implemented, in one sentence.")
            
            possible_rollback_template = PromptTemplate(input_variables=["backout_plan"],
                                                        template= "Referencing the backout plan '{backout_plan}', provide a summary of the rollback options and procedures in case of issues in one sentence.")
            
            affected_oes_template = PromptTemplate(input_variables=["affected_oes"],
                                                        template= "List the impacted OEs based on the affected OEs '{affected_oes}', providing all names if there are fewer than 5 or 8; if the list is longer, summarize at a business or entity level, such as 'many OEs' or by region or groups.")

            other_info_template = PromptTemplate(input_variables=["short_description", "justification", "risk_statement", "backout_plan", "impact_statement"],
                                                        template= "Review all the information in the change request including short description '{short_description}', justification '{justification}', risk statement '{risk_statement}', backout plan '{backout_plan}' and impact statement '{impact_statement}', and provide any additional insights that could assist in risk assessment and decision-making, in one sentence.")
            
            fewshot_example_prompt = PromptTemplate(input_variables=["input_text", "input_category"],
                                                    template="Text: {input_text}\nCategory: {input_category}\n")
            
            proposed_category_prompt = FewShotPromptTemplate(examples=self.examples, prefix="Your job is to classify a given text into either 'Application' or 'Infrastructure'.\nExamples:", example_prompt=fewshot_example_prompt, suffix="Text: {input_text}\nCategory: ", input_variables=["input_text"])
            #proposed_category_prompt = FewShotPromptTemplate(examples=self.examples, example_prompt=fewshot_example_prompt, suffix="Text: {input_text}\nCategory: ", input_variables=["input_text"])
        
            return {Settings.DESCRIPTION: description_template,
                Settings.PROBABILITY_ERROR: probability_error_template,
                Settings.APPLICATION_IMPACT: application_impact_evaluation_template,
                Settings.CHANGE_MANDETORY: change_mandetory_evaluation_template,
                Settings.TEST_STRATEGY: testing_strategy_template,
                Settings.RISK_IMPLEMENTATION: risk_cr_implementation_template,
                Settings.RISK_NOT_IMPLEMENTATION: risk_cr_not_implementation_template,
                Settings.POSSIBLE_ROLLBACK: possible_rollback_template,
                Settings.AFFECTED_OE: affected_oes_template,
                Settings.OTHER_INFO: other_info_template,
                Settings.PROPOSED_CATEGORY: proposed_category_prompt
                }
        except Exception as e:
            raise BackendException(e) 

    def get_prompt(self, prompt_type):
        if prompt_type not in self.prompt_templates:
            raise ValueError(f"Invalid prompt type: {prompt_type}")
        template = self.prompt_templates[prompt_type]
        return template