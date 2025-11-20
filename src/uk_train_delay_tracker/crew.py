import os

from crewai import LLM
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from uk_train_delay_tracker.tools.uk_train_data_fetcher import UKTrainDataFetcher




@CrewBase
class UkTrainDelayTrackerCrew:
    """UkTrainDelayTracker crew"""

    
    @agent
    def train_data_collector(self) -> Agent:
        
        return Agent(
            config=self.agents_config["train_data_collector"],
            
            
            tools=[				UKTrainDataFetcher(),
				UKTrainDataFetcher()],
            reasoning=False,
            max_reasoning_attempts=None,
            inject_date=True,
            allow_delegation=False,
            max_iter=25,
            max_rpm=None,
            
            max_execution_time=None,
            llm=LLM(
                model="openai/gpt-4o-mini",
                temperature=0.7,
            ),
            
        )
    
    @agent
    def delay_analyzer(self) -> Agent:
        
        return Agent(
            config=self.agents_config["delay_analyzer"],
            
            
            tools=[],
            reasoning=False,
            max_reasoning_attempts=None,
            inject_date=True,
            allow_delegation=False,
            max_iter=25,
            max_rpm=None,
            
            max_execution_time=None,
            llm=LLM(
                model="openai/gpt-4o-mini",
                temperature=0.7,
            ),
            
        )
    
    @agent
    def travel_advisory_reporter(self) -> Agent:
        
        return Agent(
            config=self.agents_config["travel_advisory_reporter"],
            
            
            tools=[],
            reasoning=False,
            max_reasoning_attempts=None,
            inject_date=True,
            allow_delegation=False,
            max_iter=25,
            max_rpm=None,
            
            max_execution_time=None,
            llm=LLM(
                model="openai/gpt-4o-mini",
                temperature=0.7,
            ),
            
        )
    

    
    @task
    def fetch_train_timing_data(self) -> Task:
        return Task(
            config=self.tasks_config["fetch_train_timing_data"],
            markdown=False,
            
            
        )
    
    @task
    def analyze_delay_status(self) -> Task:
        return Task(
            config=self.tasks_config["analyze_delay_status"],
            markdown=False,
            
            
        )
    
    @task
    def generate_html_travel_advisory_report(self) -> Task:
        return Task(
            config=self.tasks_config["generate_html_travel_advisory_report"],
            markdown=False,
            
            
        )
    

    @crew
    def crew(self) -> Crew:
        """Creates the UkTrainDelayTracker crew"""
        return Crew(
            agents=self.agents,  # Automatically created by the @agent decorator
            tasks=self.tasks,  # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
        )

    def _load_response_format(self, name):
        with open(os.path.join(self.base_directory, "config", f"{name}.json")) as f:
            json_schema = json.loads(f.read())

        return SchemaConverter.build(json_schema)
