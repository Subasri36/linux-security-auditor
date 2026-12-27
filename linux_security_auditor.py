from security_checks import run_all_checks
from report_generator import generate_report


def main():
    print("\n" + "=" * 50)
    print("       LINUX SECURITY AUDITOR")
    print("=" * 50)

    print("\nRunning security checks...\n")

    results = run_all_checks()

    for result in results:
        print("-" * 50)
        print(f"Check: {result['check']}")
        print(f"Status: {result['status']}")
        print(f"Details: {result['details']}")

    report_path = generate_report(results)

    print("\n" + "=" * 50)
    print("SECURITY AUDIT COMPLETED")
    print(f"Report saved at: {report_path}")
    print("=" * 50)


if __name__ == "__main__":
    main()