import mysql.connector
from colorama import Fore, Style
from datetime import datetime
            # Connect to MySQL
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Mahalakshmi25",
    database="bugtrackers"
)
cursor = db.cursor()

            # Function to add a bug
def add_bug(title, description, priority, category):
    
    cursor.execute(
        "SELECT id, name, workload FROM developers WHERE expertise=%s ORDER BY workload ASC LIMIT 1", 
        (category,)
    )
    dev = cursor.fetchone()
    if dev:
        dev_id, dev_name, workload = dev
        
        cursor.execute(
            "INSERT INTO bugs (title, description, priority, category, assigned_to, status, created_at) "
            "VALUES (%s, %s, %s, %s, %s, 'Open', NOW())",
            (title, description, priority, category, dev_id)
        )
        bug_id = cursor.lastrowid
                    
        cursor.execute("UPDATE developers SET workload = workload + 1 WHERE id = %s", (dev_id,))
                      
        cursor.execute(
            "INSERT INTO bug_history (bug_id, action, performed_by) VALUES (%s, %s, %s)",
            (bug_id, "Bug Added and Assigned", dev_name)
        )
        db.commit()
        print(Fore.GREEN + f"✅ Bug assigned to {dev_name}" + Style.RESET_ALL)
    else:
        print(Fore.RED + "❌ No developers available with expertise in this category!" + Style.RESET_ALL)

           # Function to view all bugs
def view_bugs(filter_by=None, value=None):
    query = "SELECT b.id, b.title, b.category, b.priority, b.status, d.name, b.created_at, b.resolved_at " \
            "FROM bugs b JOIN developers d ON b.assigned_to=d.id"
    params = ()
    if filter_by and value:
        query += f" WHERE {filter_by}=%s"
        params = (value,)
    cursor.execute(query, params)
    bugs = cursor.fetchall()
    if not bugs:
        print("No bugs found.")
    else:
        print("\n--- All Bugs ---")
        for bug in bugs:
            priority_color = Fore.RED if bug[3] == "High" else Fore.YELLOW if bug[3] == "Medium" else Fore.GREEN
            print(f"ID:{bug[0]} | {bug[1]} | Category:{bug[2]} | Priority:{priority_color}{bug[3]}{Style.RESET_ALL} | "
                  f"Status:{bug[4]} | Assigned To:{bug[5]} | Created:{bug[6]} | Resolved:{bug[7]}")

            # Function to resolve a bug
def resolve_bug(bug_id):
    cursor.execute("SELECT assigned_to FROM bugs WHERE id=%s AND status='Open'", (bug_id,))
    bug = cursor.fetchone()
    if bug:
        dev_id = bug[0]
        cursor.execute("UPDATE bugs SET status='Resolved', resolved_at=NOW() WHERE id=%s", (bug_id,))
        cursor.execute("UPDATE developers SET workload = workload - 1 WHERE id=%s", (dev_id,))
        # Log history
        cursor.execute(
            "INSERT INTO bug_history (bug_id, action, performed_by) VALUES (%s, %s, %s)",
            (bug_id, "Bug Resolved", "System")
        )
        db.commit()
        print(Fore.GREEN + "✅ Bug resolved successfully" + Style.RESET_ALL)
    else:
        print(Fore.RED + "❌ Bug not found or already resolved" + Style.RESET_ALL)

            # Function to view developer workload
def view_developer_workload():
    cursor.execute("SELECT name, workload, expertise FROM developers ORDER BY workload DESC")
    devs = cursor.fetchall()
    print("\n--- Developer Workload ---")
    for dev in devs:
        print(f"{dev[0]} | Expertise:{dev[2]} | Current Workload:{dev[1]}")

               # Menu system
while True:
    print("\n===== Bug Tracker Menu =====")
    print("1. Add Bug")
    print("2. View All Bugs")
    print("3. View Bugs by Priority")
    print("4. View Bugs by Developer")
    print("5. Resolve Bug")
    print("6. Developer Workload Dashboard")
    print("7. Exit")
    choice = input("Enter choice: ")

    if choice == "1":
        title = input("Enter bug title: ")
        desc = input("Enter bug description: ")
        priority = input("Enter bug priority (High/Medium/Low): ")
        category = input("Enter bug category (e.g., Backend, Frontend, Database): ")
        add_bug(title, desc, priority, category)
    elif choice == "2":
        view_bugs()
    elif choice == "3":
        priority = input("Enter priority to filter (High/Medium/Low): ")
        view_bugs("b.priority", priority)
    elif choice == "4":
        dev_name = input("Enter developer name to filter: ")
        view_bugs("d.name", dev_name)
    elif choice == "5":
        bug_id = int(input("Enter Bug ID to resolve: "))
        resolve_bug(bug_id)
    elif choice == "6":
        view_developer_workload()
    elif choice == "7":
        print("Exiting Bug Tracker...")
        break
    else:
        print("Invalid choice! Try again.")
