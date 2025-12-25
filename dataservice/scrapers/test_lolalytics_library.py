# data-service/scrapers/test_lolalytics_library.py
# A minimal, focused script to test the lolalytics-api library.

import lolalytics_api as lol
import json

def run_minimal_test():
    """
    Calls a single function from the library and prints the raw output
    or the full error traceback.
    """
    print("--- Starting Minimal Test for lolalytics-api ---")
    print("Attempting to call lol.get_tierlist(lane='top')...")

    try:
        # We will call the function for just one lane to keep the test simple.
        tierlist_data = lol.get_tierlist(n=1)

        # If the call succeeds, print the result.
        print("\n✅ API Call SUCCEEDED!")
        print("--- Raw Data Received (first 5 entries): ---")
        
        # Use repr() to get a more raw representation of the data
        print(repr(tierlist_data[:5]))
        
        # Also print as formatted JSON if possible
        try:
            print("\n--- Formatted as JSON (first 5 entries): ---")
            print(json.dumps(tierlist_data[:5], indent=2, ensure_ascii=False))
        except TypeError:
            print("  (Could not format as JSON, raw representation is above)")

    except Exception as e:
        # If the call fails for any reason, print the full, detailed error.
        import traceback
        print(f"\n❌ CRITICAL ERROR during API call: {e}")
        print("--- Full Error Traceback: ---")
        traceback.print_exc()

    print("\n--- Minimal Test Finished ---")


if __name__ == '__main__':
    # Ensure the library is installed
    try:
        import lolalytics_api
    except ImportError:
        print("FATAL ERROR: The 'lolalytics-api' library is not installed.")
        print("Please run: pip install lolalytics-api")
    else:
        run_minimal_test()

