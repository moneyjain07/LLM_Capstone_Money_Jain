import requests
import json
import sys

url = "https://api.open-meteo.com/v1/forecast?latitude=51.5074&longitude=-0.1278&current_weather=true"

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    # Handle JSON parsing errors
    try:
        data = json.loads(response.text)
    except json.JSONDecodeError as e:
        print(f"Error: Failed to parse JSON response - {e}")
        print(f"Response text: {response.text[:200]}...")  # Show first 200 chars
        sys.exit(1)

    # Validate response structure
    if "current_weather" not in data:
        print("Error: 'current_weather' key not found in API response")
        print(f"Available keys: {list(data.keys())}")
        sys.exit(1)

    weather = data["current_weather"]

    # Validate weather data structure
    if not isinstance(weather, dict):
        print(f"Error: 'current_weather' is not a dictionary. Got: {type(weather)}")
        sys.exit(1)

    # Check for required fields
    required_fields = ["temperature", "windspeed"]
    missing_fields = [field for field in required_fields if field not in weather]
    if missing_fields:
        print(f"Error: Missing required weather fields: {missing_fields}")
        print(f"Available fields: {list(weather.keys())}")
        sys.exit(1)

    # Display weather data
    print("| Metric | Value |")
    print("|--------|-------|")
    print(f"| Temperature (°C) | {weather['temperature']} |")
    print(f"| Wind Speed (km/h) | {weather['windspeed']} |")

except requests.exceptions.Timeout:
    print("Error: Request timed out. The API server took too long to respond.")
    sys.exit(1)
except requests.exceptions.ConnectionError:
    print("Error: Failed to connect to the API server. Please check your internet connection.")
    sys.exit(1)
except requests.exceptions.HTTPError as e:
    print(f"Error: HTTP error occurred - {e}")
    print(f"Status code: {response.status_code}")
    if response.status_code == 404:
        print("The requested resource was not found.")
    elif response.status_code == 500:
        print("The API server encountered an internal error.")
    sys.exit(1)
except requests.exceptions.RequestException as e:
    print(f"Error: Network request failed - {e}")
    sys.exit(1)
except KeyError as e:
    print(f"Error: Missing expected key in response - {e}")
    sys.exit(1)
except Exception as e:
    print(f"Error: An unexpected error occurred - {type(e).__name__}: {e}")
    sys.exit(1)
