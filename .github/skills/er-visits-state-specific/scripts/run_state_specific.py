"""
State-Specific ER Visits Scraper Orchestrator
Coordinates execution of individual state scrapers (NC, GA, AR, MS)

Usage:
    python run_state_specific.py                # Run all states
    python run_state_specific.py --state NC     # Run North Carolina only
    python run_state_specific.py --state GA     # Run Georgia only
    python run_state_specific.py --states NC,GA # Run specific states
"""

import sys
import argparse
import subprocess
from pathlib import Path
from datetime import datetime
import json

# ========== CONFIGURATION ==========

# Available state scrapers
STATE_SCRAPERS = {
    'NC': {
        'name': 'North Carolina',
        'script': '.github/skills/er-visits-state-specific/nc/scripts/scrape_nc.py',
        'description': 'NC DETECT County-Level ER Trends',
        'status': 'implemented'
    },
    'GA': {
        'name': 'Georgia',
        'script': '.github/skills/er-visits-state-specific/ga/scripts/scrape_ga.py',
        'description': 'GA OASIS Payor-Based ER Data',
        'status': 'implemented'
    },
    'AR': {
        'name': 'Arkansas',
        'script': '.github/skills/er-visits-state-specific/ar/scripts/scrape_ar.py',
        'description': 'Arkansas State-Specific ER Data',
        'status': 'pending'  # User will update later
    },
    'MS': {
        'name': 'Mississippi',
        'script': '.github/skills/er-visits-state-specific/ms/scripts/scrape_ms.py',
        'description': 'Mississippi State-Specific ER Data',
        'status': 'pending'  # User will update later
    }
}

OUTPUT_DIR = Path('data/state_specific')
AUDIT_FILE = OUTPUT_DIR / 'audit_trail.json'

# ========== HELPER FUNCTIONS ==========

def validate_state_code(state_code: str) -> bool:
    """Validate state code"""
    return state_code.upper() in STATE_SCRAPERS

def get_implemented_states() -> list:
    """Get list of implemented states"""
    return [code for code, config in STATE_SCRAPERS.items() if config['status'] == 'implemented']

def run_state_scraper(state_code: str) -> dict:
    """
    Run scraper for a specific state
    
    Args:
        state_code: Two-letter state code (NC, GA, AR, MS)
    
    Returns:
        Dictionary with execution results
    """
    state_code = state_code.upper()
    
    if state_code not in STATE_SCRAPERS:
        return {
            'state': state_code,
            'status': 'error',
            'message': f'Unknown state code: {state_code}'
        }
    
    config = STATE_SCRAPERS[state_code]
    
    if config['status'] != 'implemented':
        return {
            'state': state_code,
            'status': 'skipped',
            'message': f"{config['name']} scraper not yet implemented (status: {config['status']})"
        }
    
    script_path = Path(config['script'])
    
    if not script_path.exists():
        return {
            'state': state_code,
            'status': 'error',
            'message': f"Scraper script not found: {script_path}"
        }
    
    print(f"\n{'=' * 70}")
    print(f"RUNNING: {config['name']} ({state_code})")
    print(f"Script: {script_path}")
    print(f"{'=' * 70}\n")
    
    start_time = datetime.now()
    
    try:
        # Run the state-specific scraper
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # Parse output
        success = result.returncode == 0
        
        return {
            'state': state_code,
            'state_name': config['name'],
            'status': 'success' if success else 'failed',
            'return_code': result.returncode,
            'duration_seconds': duration,
            'start_time': start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'stdout': result.stdout,
            'stderr': result.stderr if result.stderr else None
        }
        
    except subprocess.TimeoutExpired:
        return {
            'state': state_code,
            'state_name': config['name'],
            'status': 'timeout',
            'message': 'Scraper exceeded 10 minute timeout',
            'duration_seconds': 600
        }
    except Exception as e:
        return {
            'state': state_code,
            'state_name': config['name'],
            'status': 'error',
            'message': str(e)
        }

def save_audit_trail(results: list):
    """Save audit trail of execution"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    audit = {
        'execution_time': datetime.now().isoformat(),
        'total_states': len(results),
        'successful': sum(1 for r in results if r['status'] == 'success'),
        'failed': sum(1 for r in results if r['status'] == 'failed'),
        'skipped': sum(1 for r in results if r['status'] == 'skipped'),
        'results': results
    }
    
    with open(AUDIT_FILE, 'w') as f:
        json.dump(audit, f, indent=2)
    
    print(f"\n✓ Audit trail saved to {AUDIT_FILE}")

# ========== MAIN FUNCTION ==========

def main():
    """Main orchestrator"""
    parser = argparse.ArgumentParser(
        description='Run state-specific ER visits scrapers',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_state_specific.py              # Run all implemented states
  python run_state_specific.py --state NC   # Run North Carolina only
  python run_state_specific.py --state GA   # Run Georgia only
  python run_state_specific.py --states NC,GA  # Run NC and GA

Available States:
  NC - North Carolina (NC DETECT portal)
  GA - Georgia (GA OASIS payor-based)
  AR - Arkansas (pending user specification)
  MS - Mississippi (pending user specification)
        """
    )
    
    parser.add_argument(
        '--state',
        type=str,
        help='Run single state scraper (NC, GA, AR, MS)'
    )
    
    parser.add_argument(
        '--states',
        type=str,
        help='Run specific states, comma-separated (e.g., NC,GA)'
    )
    
    parser.add_argument(
        '--list',
        action='store_true',
        help='List available state scrapers and exit'
    )
    
    args = parser.parse_args()
    
    # List mode
    if args.list:
        print("\nAvailable State Scrapers:")
        print("=" * 70)
        for code, config in STATE_SCRAPERS.items():
            status_icon = "✓" if config['status'] == 'implemented' else "⏳"
            print(f"{status_icon} {code:3s} - {config['name']:20s} ({config['description']})")
            print(f"       Status: {config['status']}")
        print("=" * 70)
        return 0
    
    # Determine which states to run
    states_to_run = []
    
    if args.state:
        # Single state
        state_code = args.state.upper()
        if not validate_state_code(state_code):
            print(f"✗ Error: Unknown state code '{args.state}'")
            print(f"   Valid codes: {', '.join(STATE_SCRAPERS.keys())}")
            return 1
        states_to_run = [state_code]
    
    elif args.states:
        # Multiple specific states
        state_codes = [s.strip().upper() for s in args.states.split(',')]
        for code in state_codes:
            if not validate_state_code(code):
                print(f"✗ Error: Unknown state code '{code}'")
                print(f"   Valid codes: {', '.join(STATE_SCRAPERS.keys())}")
                return 1
        states_to_run = state_codes
    
    else:
        # All implemented states
        states_to_run = get_implemented_states()
    
    # Print execution plan
    print("=" * 70)
    print("STATE-SPECIFIC ER VISITS SCRAPER ORCHESTRATOR")
    print("=" * 70)
    print(f"\nStates to run: {len(states_to_run)}")
    for code in states_to_run:
        config = STATE_SCRAPERS[code]
        print(f"  • {code} - {config['name']}")
    print()
    
    # Run scrapers
    results = []
    
    for state_code in states_to_run:
        result = run_state_scraper(state_code)
        results.append(result)
        
        # Print immediate result
        if result['status'] == 'success':
            print(f"\n✓ {result['state_name']} completed successfully")
        elif result['status'] == 'skipped':
            print(f"\n⏭️  {result.get('state_name', state_code)} skipped: {result['message']}")
        else:
            print(f"\n✗ {result.get('state_name', state_code)} failed: {result.get('message', 'Unknown error')}")
    
    # Save audit trail
    save_audit_trail(results)
    
    # Final summary
    print("\n" + "=" * 70)
    print("EXECUTION SUMMARY")
    print("=" * 70)
    
    successful = [r for r in results if r['status'] == 'success']
    failed = [r for r in results if r['status'] == 'failed']
    skipped = [r for r in results if r['status'] == 'skipped']
    
    print(f"\nTotal States: {len(results)}")
    print(f"  ✓ Successful: {len(successful)}")
    print(f"  ✗ Failed: {len(failed)}")
    print(f"  ⏭️  Skipped: {len(skipped)}")
    
    if successful:
        print("\nSuccessful:")
        for r in successful:
            print(f"  ✓ {r['state_name']} ({r.get('duration_seconds', 0):.1f}s)")
    
    if failed:
        print("\nFailed:")
        for r in failed:
            print(f"  ✗ {r.get('state_name', r['state'])}: {r.get('message', 'Unknown error')}")
    
    if skipped:
        print("\nSkipped:")
        for r in skipped:
            print(f"  ⏭️  {r.get('state_name', r['state'])}: {r['message']}")
    
    print("\n" + "=" * 70)
    
    # Return 0 if all non-skipped succeeded, 1 otherwise
    return 0 if len(failed) == 0 else 1

if __name__ == '__main__':
    sys.exit(main())
