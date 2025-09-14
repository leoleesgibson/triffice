"""
MoreLogin Profile Automation Starter
This script starts a MoreLogin profile for automation using selenium/puppeteer

🔧 QUICK SETUP:
   1. Edit PROFILE_ID below with your actual profile ID
   2. Edit AUTO_STOP_MINUTES to change the auto-stop timer
   3. Run: python traffice.py
"""

import requests
import json
import time
import threading
from typing import Dict, Optional, Any

# ================================
# CONFIGURATION VARIABLES - EDIT THESE AS NEEDED
# ================================

# MoreLogin API Credentials
API_ID = "1656829443880337"  # Your API ID
API_KEY = "fe3e1641d7cf41368b2303e08950b3e2"  # Your API Key
BASE_URL = "http://127.0.0.1:40000"  # MoreLogin API URL

# Profile Configuration
PROFILE_IDS = [                   # 🔧 ADD YOUR PROFILE IDs HERE (supports multiple profiles)
    "1961463225184231424",        # Profile 1 - replace with your first profile ID
    "1961462905272082432"      # Profile 2 - replace with your second profile ID
]
ENCRYPT_KEY = "xxx"  # Replace with your encryption key if needed
START_DELAY_BETWEEN_PROFILES = 10  # 🔧 Seconds to wait between starting profiles

# Timer Configuration
AUTO_STOP_MINUTES = 4  # 🔧 CHANGE THIS: Minutes before auto-stop
                       # Examples: 1 = 1 minute, 5 = 5 minutes, 10 = 10 minutes, 30 = 30 minutes

# Cycle/Loop Configuration
TOTAL_CYCLES = 10       # 🔧 How many times to run the whole program (0 = infinite loop)
WAIT_BETWEEN_CYCLES = 5  # 🔧 Minutes to wait between cycles after browsers close
                         # Examples: 1 = 1 minute, 5 = 5 minutes, 10 = 10 minutes

# Advanced Configuration
CLEAR_CACHE_BEFORE_START = True   # 🔧 Clear cache before starting browser
REFRESH_FINGERPRINT = True        # 🔧 Refresh browser fingerprint before start

# Cache Clearing Options (when CLEAR_CACHE_BEFORE_START = True)
CLEAR_LOCAL_STORAGE = True        # Clear LocalStorage
CLEAR_INDEXED_DB = True          # Clear IndexedDB  
CLEAR_COOKIES = True             # Clear cookies
CLEAR_EXTENSIONS = False         # Clear extensions (be careful - may break functionality)

# ================================

class MoreLoginAutomation:
    def __init__(self, base_url: str = "http://127.0.0.1:40000", api_key: Optional[str] = None, api_id: Optional[str] = None):
        """
        Initialize MoreLogin Automation client
        
        Args:
            base_url: MoreLogin API base URL (default: http://127.0.0.1:40000)
            api_key: API key for authentication (optional)
            api_id: API ID for authentication (optional)
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.api_id = api_id
        self.session = requests.Session()
        
        # Set up headers
        headers = {'Content-Type': 'application/json'}
        
        if self.api_key:
            headers['Authorization'] = self.api_key
        if self.api_id:
            headers['X-API-ID'] = self.api_id
            
        self.session.headers.update(headers)
    
    def list_profiles(self) -> Dict[str, Any]:
        """
        List available profiles in your MoreLogin account
        
        Returns:
            Dictionary containing available profiles
            
        Raises:
            Exception: If the API call fails
        """
        url = f"{self.base_url}/api/env/list"
        
        try:
            print("Fetching available profiles...")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            if result.get('code') == 0:
                profiles = result.get('data', [])
                print(f"✅ Found {len(profiles)} profiles:")
                for i, profile in enumerate(profiles, 1):
                    print(f"  {i}. ID: {profile.get('envId', 'N/A')} - Name: {profile.get('name', 'Unnamed')}")
                return result
            else:
                error_msg = result.get('msg', 'Unknown error')
                raise Exception(f"API returned error code {result.get('code')}: {error_msg}")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to connect to MoreLogin API: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Invalid JSON response from API: {str(e)}")

    def start_profile(self, 
                     env_id: Optional[str] = None, 
                     unique_id: Optional[int] = None,
                     is_headless: bool = False,
                     encrypt_key: Optional[str] = None,
                     cdp_evasion: bool = False) -> Dict[str, Any]:
        """
        Start a MoreLogin profile for automation
        
        Args:
            env_id: Profile ID (string)
            unique_id: Profile order number (integer) 
            is_headless: Whether to start in headless mode
            encrypt_key: Private key for end-to-end encryption
            cdp_evasion: Enable CDP Feature Evasion to reduce detection risk
            
        Returns:
            Dictionary containing response data with envId and debugPort
            
        Raises:
            Exception: If the API call fails or returns an error
        """
        
        # Build request payload
        payload = {}
        
        if env_id:
            payload['envId'] = env_id
        if unique_id is not None:
            payload['uniqueId'] = unique_id
        if is_headless:
            payload['isHeadless'] = is_headless
        if encrypt_key:
            payload['encryptKey'] = encrypt_key
        if cdp_evasion:
            payload['cdpEvasion'] = cdp_evasion
        
        # Make API request
        url = f"{self.base_url}/api/env/start"
        
        try:
            print(f"Starting profile with payload: {json.dumps(payload, indent=2)}")
            print(f"Request URL: {url}")
            print(f"Request headers: {dict(self.session.headers)}")
            
            response = self.session.post(url, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            print(f"API Response: {json.dumps(result, indent=2)}")
            
            # Check if the response indicates success
            if result.get('code') == 0:
                print(f"✅ Profile started successfully!")
                print(f"Profile ID: {result['data']['envId']}")
                print(f"Debug Port: {result['data']['debugPort']}")
                print(f"Debug URL: http://127.0.0.1:{result['data']['debugPort']}")
                return result
            else:
                error_msg = result.get('msg', 'Unknown error')
                raise Exception(f"API returned error code {result.get('code')}: {error_msg}")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to connect to MoreLogin API: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Invalid JSON response from API: {str(e)}")
    
    def stop_profile(self, 
                    env_id: Optional[str] = None, 
                    unique_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Stop a MoreLogin profile
        
        Args:
            env_id: Profile ID (string)
            unique_id: Profile order number (integer) 
            
        Returns:
            Dictionary containing response data
            
        Raises:
            Exception: If the API call fails or returns an error
        """
        
        # Build request payload
        payload = {}
        
        if env_id:
            payload['envId'] = env_id
        if unique_id is not None:
            payload['uniqueId'] = unique_id
        
        # Make API request
        url = f"{self.base_url}/api/env/close"
        
        try:
            print(f"Stopping profile with payload: {json.dumps(payload, indent=2)}")
            
            response = self.session.post(url, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            
            # Check if the response indicates success
            if result.get('code') == 0:
                print(f"✅ Profile stopped successfully!")
                print(f"Profile ID: {result['data']['envId']}")
                return result
            else:
                error_msg = result.get('msg', 'Unknown error')
                raise Exception(f"API returned error code {result.get('code')}: {error_msg}")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to connect to MoreLogin API: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Invalid JSON response from API: {str(e)}")

    def clear_profile_cache(self,
                           env_id: Optional[str] = None,
                           unique_id: Optional[int] = None,
                           local_storage: bool = True,
                           indexed_db: bool = True,
                           cookie: bool = True,
                           extension: bool = False) -> Dict[str, Any]:
        """
        Clear local profile cache
        
        Args:
            env_id: Profile ID (string)
            unique_id: Profile order number (integer)
            local_storage: Whether to clear LocalStorage
            indexed_db: Whether to clear IndexedDB
            cookie: Whether to clear cookies
            extension: Whether to clear extensions
            
        Returns:
            Dictionary containing response data
            
        Raises:
            Exception: If the API call fails or returns an error
        """
        
        # Build request payload
        payload = {}
        
        if env_id:
            payload['envId'] = env_id
        if unique_id is not None:
            payload['uniqueId'] = unique_id
        
        payload['localStorage'] = local_storage
        payload['indexedDB'] = indexed_db
        payload['cookie'] = cookie
        payload['extension'] = extension
        
        # Make API request
        url = f"{self.base_url}/api/env/removeLocalCache"
        
        try:
            print(f"🧹 Clearing profile cache...")
            print(f"  LocalStorage: {local_storage}, IndexedDB: {indexed_db}")
            print(f"  Cookies: {cookie}, Extensions: {extension}")
            
            response = self.session.post(url, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            
            # Check if the response indicates success
            if result.get('code') == 0:
                print(f"✅ Profile cache cleared successfully!")
                return result
            else:
                error_msg = result.get('msg', 'Unknown error')
                raise Exception(f"API returned error code {result.get('code')}: {error_msg}")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to connect to MoreLogin API: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Invalid JSON response from API: {str(e)}")

    def refresh_fingerprint(self,
                          env_id: Optional[str] = None,
                          unique_id: Optional[int] = None,
                          ua_version: Optional[int] = None) -> Dict[str, Any]:
        """
        Refresh browser fingerprint
        
        Args:
            env_id: Profile ID (string)
            unique_id: Profile order number (integer)
            ua_version: UA version (optional)
            
        Returns:
            Dictionary containing response data
            
        Raises:
            Exception: If the API call fails or returns an error
        """
        
        # Build request payload
        payload = {}
        
        if env_id:
            payload['envId'] = env_id
        if unique_id is not None:
            payload['uniqueId'] = unique_id
        if ua_version is not None:
            payload['uaVersion'] = ua_version
        
        # Make API request
        url = f"{self.base_url}/api/env/fingerprint/refresh"
        
        try:
            print(f"🔄 Refreshing browser fingerprint...")
            
            response = self.session.post(url, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            
            # Check if the response indicates success
            if result.get('code') == 0:
                print(f"✅ Browser fingerprint refreshed successfully!")
                return result
            else:
                error_msg = result.get('msg', 'Unknown error')
                raise Exception(f"API returned error code {result.get('code')}: {error_msg}")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to connect to MoreLogin API: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Invalid JSON response from API: {str(e)}")

    def get_profile_status(self, env_id: str) -> Dict[str, Any]:
        """
        Get the browser profile running status
        
        Args:
            env_id: Profile ID (string)
            
        Returns:
            Dictionary containing profile status data
            
        Raises:
            Exception: If the API call fails or returns an error
        """
        
        # Build request payload
        payload = {"envId": env_id}
        
        # Make API request
        url = f"{self.base_url}/api/env/status"
        
        try:
            response = self.session.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            # Check if the response indicates success
            if result.get('code') == 0:
                data = result.get('data', {})
                status = data.get('status', 'unknown')
                local_status = data.get('localStatus', 'unknown')
                debug_port = data.get('debugPort', 'N/A')
                
                print(f"📊 Profile {env_id} status: {status} (local: {local_status})")
                if debug_port != 'N/A':
                    print(f"   Debug port: {debug_port}")
                
                return result
            else:
                error_msg = result.get('msg', 'Unknown error')
                raise Exception(f"API returned error code {result.get('code')}: {error_msg}")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to connect to MoreLogin API: {str(e)}")
        except json.JSONDecodeError as e:
            raise Exception(f"Invalid JSON response from API: {str(e)}")

    def get_selenium_webdriver_url(self, debug_port: str) -> str:
        """
        Get the WebDriver URL for Selenium automation
        
        Args:
            debug_port: Debug port returned from start_profile()
            
        Returns:
            WebDriver URL string
        """
        return f"http://127.0.0.1:{debug_port}"
    
    def wait_for_profile_ready(self, debug_port: str, timeout: int = 30) -> bool:
        """
        Wait for the profile to be ready for automation
        
        Args:
            debug_port: Debug port to check
            timeout: Maximum time to wait in seconds
            
        Returns:
            True if profile is ready, False if timeout
        """
        start_time = time.time()
        check_url = f"http://127.0.0.1:{debug_port}/json/version"
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(check_url, timeout=5)
                if response.status_code == 200:
                    print(f"✅ Profile is ready for automation!")
                    return True
            except requests.exceptions.RequestException:
                pass
            
            print(f"⏳ Waiting for profile to be ready... ({int(time.time() - start_time)}s)")
            time.sleep(2)
        
        print(f"❌ Profile not ready after {timeout} seconds")
        return False

    def schedule_auto_stop(self, env_id: str, delay_minutes: int = 5):
        """
        Schedule automatic profile stop after specified delay
        
        Args:
            env_id: Profile ID to stop
            delay_minutes: Minutes to wait before stopping (default: 5)
        """
        def auto_stop():
            print(f"\n⏰ Auto-stop timer: {delay_minutes} minutes elapsed")
            try:
                self.stop_profile(env_id=env_id)
                print(f"✅ Profile {env_id} automatically stopped after {delay_minutes} minutes")
            except Exception as e:
                print(f"❌ Failed to auto-stop profile: {str(e)}")
        
        # Schedule the auto-stop
        timer = threading.Timer(delay_minutes * 60, auto_stop)
        timer.daemon = True  # Dies when main thread dies
        timer.start()
        
        print(f"⏰ Auto-stop scheduled: Profile will stop in {delay_minutes} minutes")
        return timer


def run_automation_cycle():
    """
    Run one complete automation cycle (start profiles, wait, stop)
    Returns: (success: bool, started_profiles: dict)
    """
    # Validate configuration
    valid_profiles = [pid for pid in PROFILE_IDS if pid and pid != "YOUR_SECOND_PROFILE_ID"]
    
    if not valid_profiles:
        print("❌ ERROR: Please update PROFILE_IDS with your actual profile IDs!")
        print("📝 Edit the PROFILE_IDS list at the top of this file")
        print("   Example: PROFILE_IDS = ['1961463225184231424', '1234567890123456789']")
        return False, {}
        
    print(f"🔧 Found {len(valid_profiles)} profile(s) to start")
    
    # Initialize the automation client
    client = MoreLoginAutomation(base_url=BASE_URL, api_key=API_KEY, api_id=API_ID)
    
    # First, let's see what profiles are available
    print("🔍 Checking available profiles...")
    try:
        profiles_result = client.list_profiles()
        print()
    except Exception as list_error:
        print(f"⚠️ Could not list profiles: {str(list_error)}")
        print("Proceeding with the specified profile IDs...\n")
    
    # Keep track of started profiles and their timers
    started_profiles = {}
    auto_stop_timers = []
    
    # Start each profile one at a time
    for i, profile_id in enumerate(valid_profiles, 1):
        print(f"{'='*60}")
        print(f"🚀 Starting Profile {i}/{len(valid_profiles)}: {profile_id}")
        print(f"{'='*60}")
        
        try:
            # Check current status first
            print(f"📊 Checking current status of profile {profile_id}...")
            try:
                status_result = client.get_profile_status(profile_id)
                current_status = status_result['data']['status']
                if current_status == 'running':
                    print(f"⚠️ Profile {profile_id} is already running!")
                    debug_port = status_result['data'].get('debugPort')
                    if debug_port:
                        started_profiles[profile_id] = debug_port
                        print(f"✅ Using existing session - Debug Port: {debug_port}")
                    continue
            except Exception as status_error:
                print(f"⚠️ Could not check status: {str(status_error)}")
                print("Attempting to start anyway...\n")
            
            # Advanced pre-start operations
            print("🔧 Performing advanced setup...")
            
            # Clear cache if enabled
            if CLEAR_CACHE_BEFORE_START:
                try:
                    client.clear_profile_cache(
                        env_id=profile_id,
                        local_storage=CLEAR_LOCAL_STORAGE,
                        indexed_db=CLEAR_INDEXED_DB,
                        cookie=CLEAR_COOKIES,
                        extension=CLEAR_EXTENSIONS
                    )
                except Exception as cache_error:
                    print(f"⚠️ Could not clear cache: {str(cache_error)}")
                    print("Continuing anyway...\n")
            
            # Refresh fingerprint if enabled
            if REFRESH_FINGERPRINT:
                try:
                    client.refresh_fingerprint(env_id=profile_id)
                except Exception as fingerprint_error:
                    print(f"⚠️ Could not refresh fingerprint: {str(fingerprint_error)}")
                    print("Continuing anyway...\n")
            
            # Start the profile
            print(f"🚀 Starting profile {profile_id}...")
            result = client.start_profile(
                env_id=profile_id,
                is_headless=False,  # Set to True for headless mode
                encrypt_key=ENCRYPT_KEY,
                cdp_evasion=True  # Enable CDP evasion to reduce detection
            )
            
            # Extract debug port
            debug_port = result['data']['debugPort']
            started_profiles[profile_id] = debug_port
            
            # Wait for profile to be ready
            print("⏳ Waiting for profile to initialize...")
            if client.wait_for_profile_ready(debug_port):
                
                # Get WebDriver URL for Selenium
                webdriver_url = client.get_selenium_webdriver_url(debug_port)
                
                print(f"\n🎉 PROFILE {i} READY FOR AUTOMATION!")
                print(f"Profile ID: {result['data']['envId']}")
                print(f"Debug Port: {debug_port}")
                print(f"WebDriver URL: {webdriver_url}")
                print(f"Chrome DevTools: http://127.0.0.1:{debug_port}")
                
                # Schedule auto-stop for this profile
                auto_stop_timer = client.schedule_auto_stop(env_id=profile_id, delay_minutes=AUTO_STOP_MINUTES)
                auto_stop_timers.append((profile_id, auto_stop_timer))
                
            else:
                print(f"❌ Profile {profile_id} failed to start within timeout period")
                continue
                
            # Wait before starting next profile (except for the last one)
            if i < len(valid_profiles):
                print(f"\n⏳ Waiting {START_DELAY_BETWEEN_PROFILES} seconds before starting next profile...")
                time.sleep(START_DELAY_BETWEEN_PROFILES)
                
        except Exception as profile_error:
            print(f"❌ Failed to start profile {profile_id}: {str(profile_error)}")
            continue
    
    # Show summary
    if started_profiles:
        print(f"\n{'='*60}")
        print(f"🎉 SUMMARY: {len(started_profiles)} PROFILES RUNNING")
        print(f"{'='*60}")
        for profile_id, debug_port in started_profiles.items():
            print(f"Profile {profile_id}: http://127.0.0.1:{debug_port}")
        print(f"{'='*60}")
        
        print(f"\n🤖 All profiles are now running for automation...")
        print(f"💡 You can:")
        print(f"   - Use Selenium/Puppeteer to automate the browsers")
        print(f"   - Press Ctrl+C to stop all profiles and exit")
        print(f"   - Wait {AUTO_STOP_MINUTES} minutes for automatic stop and next cycle")
        
        try:
            # Keep the main thread alive so the timers can work
            print(f"\n⏰ Monitoring profiles... (Auto-stop in {AUTO_STOP_MINUTES} minutes)")
            while any(timer.is_alive() for _, timer in auto_stop_timers):
                time.sleep(1)
                
            # All timers finished - profiles should be stopped
            print(f"\n✅ All profiles automatically stopped after {AUTO_STOP_MINUTES} minutes")
            return True, started_profiles
                
        except KeyboardInterrupt:
            print(f"\n🛑 Manual stop requested...")
            
            # Cancel all timers
            for profile_id, timer in auto_stop_timers:
                timer.cancel()
            
            # Stop all profiles
            for profile_id in started_profiles.keys():
                try:
                    client.stop_profile(env_id=profile_id)
                    print(f"✅ Profile {profile_id} stopped manually")
                except Exception as stop_error:
                    print(f"❌ Error stopping profile {profile_id}: {str(stop_error)}")
            
            return False, started_profiles  # Return False to indicate manual stop
    else:
        print("❌ No profiles were started successfully!")
        return False, {}


def main():
    """
    Multi-cycle MoreLogin automation starter
    """
    
    try:
        # Validate configuration
        valid_profiles = [pid for pid in PROFILE_IDS if pid and pid != "YOUR_SECOND_PROFILE_ID"]
        
        if not valid_profiles:
            print("❌ ERROR: Please update PROFILE_IDS with your actual profile IDs!")
            return
        
        # Display current configuration
        print("📋 Multi-Cycle Automation Configuration:")
        print(f"   Profile IDs: {valid_profiles}")
        print(f"   Total cycles: {'∞ (infinite)' if TOTAL_CYCLES == 0 else TOTAL_CYCLES}")
        print(f"   Wait between cycles: {WAIT_BETWEEN_CYCLES} minutes")
        print(f"   Auto-stop timer per cycle: {AUTO_STOP_MINUTES} minutes")
        print(f"   Start delay between profiles: {START_DELAY_BETWEEN_PROFILES} seconds")
        print(f"   Clear cache: {CLEAR_CACHE_BEFORE_START}")
        print(f"   Refresh fingerprint: {REFRESH_FINGERPRINT}")
        if CLEAR_CACHE_BEFORE_START:
            print(f"   Cache options: Storage={CLEAR_LOCAL_STORAGE}, DB={CLEAR_INDEXED_DB}, Cookies={CLEAR_COOKIES}")
        print(f"   API ID: {API_ID}")
        print()
        
        # Cycle loop
        cycle_count = 0
        
        while True:
            cycle_count += 1
            
            # Check if we should stop (if TOTAL_CYCLES > 0)
            if TOTAL_CYCLES > 0 and cycle_count > TOTAL_CYCLES:
                print(f"🏁 Completed all {TOTAL_CYCLES} cycles. Program finished!")
                break
            
            print(f"\n{'='*70}")
            print(f"🔄 STARTING CYCLE {cycle_count}" + (f"/{TOTAL_CYCLES}" if TOTAL_CYCLES > 0 else " (∞)"))
            print(f"{'='*70}")
            
            # Run one automation cycle
            success, started_profiles = run_automation_cycle()
            
            # If user pressed Ctrl+C, break the loop
            if not success:
                print(f"\n🛑 Cycle interrupted by user. Exiting program.")
                break
            
            # Show cycle completion
            print(f"\n✅ Cycle {cycle_count} completed successfully!")
            
            # Check if this was the last cycle
            if TOTAL_CYCLES > 0 and cycle_count >= TOTAL_CYCLES:
                print(f"🏁 Completed all {TOTAL_CYCLES} cycles. Program finished!")
                break
            
            # Wait before next cycle
            if TOTAL_CYCLES == 0 or cycle_count < TOTAL_CYCLES:
                print(f"\n⏳ Waiting {WAIT_BETWEEN_CYCLES} minutes before next cycle...")
                print(f"💡 Press Ctrl+C during this wait to stop the program")
                
                try:
                    # Wait with progress indication
                    for minute in range(WAIT_BETWEEN_CYCLES):
                        remaining = WAIT_BETWEEN_CYCLES - minute
                        print(f"   ⏰ {remaining} minute(s) remaining until next cycle...")
                        time.sleep(60)  # Sleep 1 minute
                        
                    print(f"✅ Wait completed. Starting next cycle...\n")
                    
                except KeyboardInterrupt:
                    print(f"\n🛑 Program stopped during wait period.")
                    break
        
        print(f"\n🎉 Multi-cycle automation program completed!")
        print(f"   Total cycles run: {cycle_count}")
        
    except Exception as e:
        print(f"❌ Error in main program: {str(e)}")


if __name__ == "__main__":
    main()
