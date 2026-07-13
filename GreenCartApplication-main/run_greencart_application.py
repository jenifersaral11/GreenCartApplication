import os, sys, subprocess, webbrowser, time

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=" * 50)
    print("🌱  GreenCart Portable Launcher")
    print("=" * 50)
    print()

    print("-----------------------------------------------")
    print("🧑  Admin Setup Options")
    print("-----------------------------------------------")
    print(" [1] Use existing admin account")
    print(" [2] Create a new admin account")
    print("-----------------------------------------------")
    choice = input("Choose option (1 or 2): ").strip()

    # Detect project root dynamically
    if getattr(sys, 'frozen', False):  # running as .exe
        exe_dir = os.path.dirname(sys.executable)
        possible_paths = [
            exe_dir,
            os.path.join(exe_dir, ".."),
            os.path.join(exe_dir, "..", "..")
        ]
        manage_path = None
        for path in possible_paths:
            candidate = os.path.join(os.path.abspath(path), "manage.py")
            if os.path.exists(candidate):
                manage_path = candidate
                base_dir = os.path.abspath(path)
                break
        if not manage_path:
            print("⚠️  manage.py not found. Please place portable_launcher.exe next to or below manage.py.")
            input("Press Enter to exit...")
            return
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        manage_path = os.path.join(base_dir, "manage.py")

    os.chdir(base_dir)

    if choice == "1":
        print("\n✅ Using existing admin account.")
        print("   Username: Admin")
        print("   Password: admin@123")
        print()
        time.sleep(3)
    elif choice == "2":
        print("⚙️  Creating a new admin account...")
        subprocess.run(["python", manage_path, "createsuperuser"])
    else:
        print("⚠️ Invalid choice.")
        return

    print("\n🚀 Starting Django server...")
    server = subprocess.Popen(["python", manage_path, "runserver", "127.0.0.1:8000"])

    time.sleep(3)
    webbrowser.open("http://127.0.0.1:8000")

    print("\n✅ GreenCart is running locally!")
    print("🌐 Website: http://127.0.0.1:8000")
    print("🔑 Admin: http://127.0.0.1:8000/admin/")
    print("Press Ctrl+C in this window to stop the server.")

    try:
        server.wait()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped.")

if __name__ == "__main__":
    main()
