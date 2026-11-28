"""Walk through the seven stages or regenerate numerical results in batch mode."""
import argparse
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--interactive", action="store_true", help="Start the guided demo (default)")
    mode.add_argument("--batch", action="store_true", help="Run calculations without prompts or windows")
    parser.add_argument("--stage", choices=("all", "frame", "registration", "kinematics", "coverage",
                                           "calibration", "localization", "error_analysis", "phantom"),
                        help="Run the selected stage in batch mode")
    args = parser.parse_args()
    if args.interactive and args.stage:
        parser.error("Omit --stage to start the full interactive walkthrough.")
    if args.batch or args.stage:
        from batch_demo import main as batch
        batch(args.stage or "all")
    else:
        from interactive_demo import main as guided
        guided()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nWalkthrough closed.")
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)

# Authors: Serhat Yaylacam, Elisa Goncalves
