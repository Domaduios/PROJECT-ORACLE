"""
Debug script to test analysis functionality
"""
import sys
from pathlib import Path

# Test if analyzer works
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.analyzer import analyze_repository

def test_analysis():
    print("=" * 60)
    print(" Testing Analysis Engine")
    print("=" * 60)
    print()

    # Check storage path
    storage_path = Path("./storage/uploads")
    print(f"Storage path: {storage_path.absolute()}")
    print(f"Storage exists: {storage_path.exists()}")

    if not storage_path.exists():
        print("Creating storage directory...")
        storage_path.mkdir(parents=True, exist_ok=True)

    # List all project directories
    print("\nLooking for uploaded projects...")
    if storage_path.exists():
        for user_dir in storage_path.iterdir():
            if user_dir.is_dir():
                print(f"\nUser: {user_dir.name}")
                for project_dir in user_dir.iterdir():
                    if project_dir.is_dir():
                        print(f"  Project: {project_dir.name}")
                        repo_dir = project_dir / "repo"
                        if repo_dir.exists():
                            print(f"    Repo dir: {repo_dir}")
                            print(f"    Files: {len(list(repo_dir.rglob('*')))}")

                            # Try to analyze
                            print(f"\n    Running analysis...")
                            try:
                                result = analyze_repository(repo_dir)
                                print(f"    ✅ Analysis succeeded!")
                                print(f"       Files analyzed: {result['metrics']['files_analyzed']}")
                                print(f"       Total lines: {result['metrics']['total_lines']}")
                                print(f"       Findings: {result['metrics']['findings_total']}")
                            except Exception as e:
                                print(f"    ❌ Analysis failed: {e}")
                                import traceback
                                traceback.print_exc()

if __name__ == "__main__":
    test_analysis()
