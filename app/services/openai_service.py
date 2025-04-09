import os
from langchain_core.runnables import RunnableParallel
from langchain_core.output_parsers import StrOutputParser
from langchain_openai.chat_models import ChatOpenAI, AzureChatOpenAI
from services.prompt_creator_service import CRPromptBuilder
from config.settings import Settings
from api.schemas.cr_assitance_schemas import ChangeRequestUIData
from utils.log_config import logger
from utils.custom_exceptions import BackendException

class AzureOpenClient:
    def __init__(self) -> None:
        self.llm = AzureChatOpenAI(openai_api_version=os.environ["AZURE_OPENAI_API_VERSION"],
                                    azure_deployment=os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT_NAME"], temperature=Settings.TEMPRATURE, max_tokens=64)
        self.prompt_builder = CRPromptBuilder()
        self.parallel_runner = self._initialize_parallel_runner()

    def _initialize_parallel_runner(self):
        
        description_chain = self.prompt_builder.get_prompt(Settings.DESCRIPTION) | self.llm | StrOutputParser()
        probability_error_chain = self.prompt_builder.get_prompt(Settings.PROBABILITY_ERROR) | self.llm | StrOutputParser()
        application_impact_chain = self.prompt_builder.get_prompt(Settings.APPLICATION_IMPACT) | self.llm | StrOutputParser()
        change_mandetory_chain = self.prompt_builder.get_prompt(Settings.CHANGE_MANDETORY) | self.llm | StrOutputParser()
        test_strategy_chain = self.prompt_builder.get_prompt(Settings.TEST_STRATEGY) | self.llm | StrOutputParser()
        risk_implemntation_chain = self.prompt_builder.get_prompt(Settings.RISK_IMPLEMENTATION) | self.llm | StrOutputParser()
        risk_not_implemntation_chain = self.prompt_builder.get_prompt(Settings.RISK_NOT_IMPLEMENTATION) | self.llm | StrOutputParser()
        possible_rollback_chain = self.prompt_builder.get_prompt(Settings.POSSIBLE_ROLLBACK) | self.llm | StrOutputParser()
        affected_oe_chain = self.prompt_builder.get_prompt(Settings.AFFECTED_OE) | self.llm | StrOutputParser()
        other_info_chain = self.prompt_builder.get_prompt(Settings.OTHER_INFO) | self.llm | StrOutputParser()
        proposed_category_chain = self.prompt_builder.get_prompt(Settings.PROPOSED_CATEGORY) | self.llm | StrOutputParser()

        return RunnableParallel({
            Settings.DESCRIPTION: description_chain,
            Settings.PROBABILITY_ERROR: probability_error_chain,
            Settings.APPLICATION_IMPACT: application_impact_chain,
            Settings.CHANGE_MANDETORY: change_mandetory_chain,
            Settings.TEST_STRATEGY: test_strategy_chain,
            Settings.RISK_IMPLEMENTATION: risk_implemntation_chain,
            Settings.RISK_NOT_IMPLEMENTATION: risk_not_implemntation_chain,
            Settings.POSSIBLE_ROLLBACK: possible_rollback_chain,
            Settings.AFFECTED_OE: affected_oe_chain,
            Settings.OTHER_INFO: other_info_chain,
            Settings.PROPOSED_CATEGORY: proposed_category_chain
        })

    def generate_report_for_cr(self, cr_row):
        try:
            inputs = {"short_description": cr_row["Short description"],
                    "justification":cr_row["Justification"],
                    "risk_statement": cr_row["Risk Statement"],
                    "backout_plan": cr_row["Backout plan"],
                    "impact_statement": cr_row["Impact Statement"],
                    "pre_implementation_tests": cr_row["Pre Implementation Tests"],
                    "affected_oes": cr_row["Affected OEs"],
                    "input_text": cr_row["Short description"]#For Proposed Category
                    }
            llm_cr_response = self.parallel_runner.invoke(inputs)
            #TODO: Check whether proposed CR classification is either App / Infra
            #TODO: Need to remove in future with pydantic model of langchain
            llm_cr_response["proposed_cr_category"] = "Application" if "Application" in llm_cr_response["proposed_cr_category"] else "Infrastructure"
            logger.info(f"LLM Response: {llm_cr_response}")
            return llm_cr_response
        except Exception as e:
            logger.error(f"{str(e)}")
            raise BackendException(str(e))