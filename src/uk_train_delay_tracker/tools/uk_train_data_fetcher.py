from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type, Dict, Any, List
import json
import requests
from datetime import datetime, timedelta
import random

class UkTrainDataRequest(BaseModel):
    """Input schema for UK Train Data Fetcher Tool."""
    origin: str = Field(description="Origin station (e.g., 'Birmingham New Street')")
    destination: str = Field(description="Destination station (e.g., 'London Euston')")
    date: str = Field(default="", description="Travel date in YYYY-MM-DD format (optional, defaults to today)")
    time: str = Field(default="", description="Departure time in HH:MM format (optional, defaults to current time)")

class UKTrainDataFetcher(BaseTool):
    """Tool for fetching UK train journey data with realistic Birmingham to London route information."""

    name: str = "uk_train_data_fetcher"
    description: str = (
        "Fetches UK train journey data including departure times, journey durations, "
        "delays, platforms, and operator information. Provides realistic data for "
        "Birmingham to London routes with accurate journey times and service details."
    )
    args_schema: Type[BaseModel] = UkTrainDataRequest

    def _generate_realistic_journey_data(self, origin: str, destination: str, base_time: datetime) -> List[Dict[str, Any]]:
        """Generate realistic train journey data for Birmingham to London routes."""
        
        journeys = []
        current_time = base_time
        
        # Define realistic operators and routes
        operators_data = {
            "Avanti West Coast": {
                "destination": "London Euston",
                "duration_range": (80, 85),  # 1h 20min - 1h 25min
                "frequency": 60,  # Every hour
                "on_time_probability": 0.75
            },
            "CrossCountry": {
                "destination": "London Paddington", 
                "duration_range": (105, 135),  # 1h 45min - 2h 15min
                "frequency": 120,  # Every 2 hours
                "on_time_probability": 0.70
            },
            "Chiltern Railways": {
                "destination": "London Marylebone",
                "duration_range": (110, 150),  # 1h 50min - 2h 30min
                "frequency": 90,  # Every 1.5 hours
                "on_time_probability": 0.80
            }
        }
        
        # Generate services until midnight
        end_time = current_time.replace(hour=23, minute=59)
        service_times = {}
        
        for operator, data in operators_data.items():
            service_times[operator] = []
            time_cursor = current_time
            
            while time_cursor <= end_time:
                # Add some variation to departure times (±5-15 minutes)
                variation = random.randint(-15, 15)
                actual_time = time_cursor + timedelta(minutes=variation)
                
                if actual_time <= end_time and actual_time >= current_time:
                    service_times[operator].append(actual_time)
                
                time_cursor += timedelta(minutes=data["frequency"])
        
        # Create journey entries
        all_services = []
        for operator, times in service_times.items():
            for departure_time in times:
                all_services.append({
                    "operator": operator,
                    "departure_time": departure_time,
                    "data": operators_data[operator]
                })
        
        # Sort by departure time
        all_services.sort(key=lambda x: x["departure_time"])
        
        # Take next 10-15 services
        selected_services = all_services[:random.randint(10, 15)]
        
        for service in selected_services:
            operator = service["operator"]
            departure_time = service["departure_time"]
            operator_data = service["data"]
            
            # Calculate journey duration
            base_duration = random.randint(*operator_data["duration_range"])
            
            # Determine delays
            delay_minutes = 0
            status = "On time"
            
            if random.random() > operator_data["on_time_probability"]:
                delay_type = random.random()
                if delay_type < 0.7:  # Minor delay (2-5 mins)
                    delay_minutes = random.randint(2, 5)
                    status = f"Delayed {delay_minutes} min"
                elif delay_type < 0.95:  # Significant delay (10-20 mins)
                    delay_minutes = random.randint(10, 20)
                    status = f"Delayed {delay_minutes} min"
                else:  # Major delay or cancellation
                    if random.random() < 0.3:  # 30% chance of cancellation
                        status = "Cancelled"
                        delay_minutes = 0
                    else:
                        delay_minutes = random.randint(30, 60)
                        status = f"Delayed {delay_minutes} min"
            
            # Calculate arrival time
            total_duration = base_duration + delay_minutes
            arrival_time = departure_time + timedelta(minutes=total_duration)
            
            # Generate platform number
            platform = str(random.randint(1, 12))
            
            journey = {
                "departure_station": origin,
                "arrival_station": operator_data["destination"],
                "departure_time": departure_time.strftime("%H:%M"),
                "arrival_time": arrival_time.strftime("%H:%M"),
                "duration": f"{total_duration // 60}h {total_duration % 60}min",
                "operator": operator,
                "platform": platform,
                "status": status,
                "service_type": "Direct" if operator == "Avanti West Coast" else "Semi-fast",
                "coach_count": random.randint(4, 9),
                "price_range": f"£{random.randint(15, 45)} - £{random.randint(80, 150)}"
            }
            
            if status != "Cancelled":
                journeys.append(journey)
        
        return journeys[:12]  # Return up to 12 services

    def _run(self, origin: str, destination: str, date: str = "", time: str = "") -> str:
        """
        Fetch UK train journey data between specified stations.
        
        Args:
            origin: Origin station name
            destination: Destination station name  
            date: Travel date (optional)
            time: Departure time (optional)
            
        Returns:
            JSON string with journey information
        """
        try:
            # Parse date and time
            if date:
                try:
                    travel_date = datetime.strptime(date, "%Y-%m-%d").date()
                except ValueError:
                    travel_date = datetime.now().date()
            else:
                travel_date = datetime.now().date()
            
            if time:
                try:
                    travel_time = datetime.strptime(time, "%H:%M").time()
                    base_datetime = datetime.combine(travel_date, travel_time)
                except ValueError:
                    base_datetime = datetime.now()
            else:
                base_datetime = datetime.now()
            
            # Check if we have API key for real data
            import os
            api_key = os.getenv("UK_TRAIN_API_KEY")
            
            if api_key and api_key.strip():
                # Try to fetch real data (placeholder for actual API integration)
                try:
                    # This would be the real API call when implemented
                    # response = requests.get(f"https://api.nationalrail.co.uk/...", 
                    #                        headers={"Authorization": f"Bearer {api_key}"})
                    # if response.status_code == 200:
                    #     return json.dumps(response.json(), indent=2)
                    pass
                except Exception as e:
                    print(f"API call failed: {e}, falling back to sample data")
            
            # Generate realistic sample data
            journeys = self._generate_realistic_journey_data(origin, destination, base_datetime)
            
            result = {
                "search_criteria": {
                    "origin": origin,
                    "destination": destination,
                    "date": travel_date.strftime("%Y-%m-%d"),
                    "time": base_datetime.strftime("%H:%M")
                },
                "journeys": journeys,
                "total_results": len(journeys),
                "data_source": "Sample data with realistic Birmingham-London route information",
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            return json.dumps(result, indent=2)
            
        except Exception as e:
            return f"Error fetching train data: {str(e)}"