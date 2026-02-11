### ✈️ Flight Management System - Database Application

**Overview**
This is a command-line interface (CLI) application developed in Python to manage essential information about an airline's flights, pilots, and destinations. It was built using the built-in `sqlite3` library to demonstrate relational database design, CRUD operations, and advanced SQL querying.

**Features**
The application includes a fully functional menu system that allows users to:

- **Add, View, and Update Flights:** Retrieve flights based on multiple criteria (like destination or status) and modify schedules.

- **Assign Pilots:** Securely assign pilots to flights and view individual pilot schedules.

- **Manage Destinations:** View and update destination information.

- **Generate Reports:** View aggregated data, such as the total number of flights per destination and flights assigned per pilot.

**Project Structure**

- `main.py`: The core Python application containing the `DBOperations` class, UI menus, and SQL queries.
- `DBName.db`: The SQLite database file containing the pre-populated relational tables (Flights, Pilots, Destinations). _(Note: Update this filename if you named your `.db` file something else)._

**How to Run the Application (GitHub CodeSpaces)**
This application is designed to be easily tested within GitHub CodeSpaces.

1. Click on the green **Code** button at the top of this repository and select **Create codespace on main**.

2. Wait a moment for the cloud-hosted Visual Studio Code environment to initialize.

3. Once the environment is ready, open the Terminal at the bottom of the screen.
4. Run the application by typing the following command and pressing Enter:

```bash
python main.py

```

(Alternatively, you can click the "Play" button in the top right corner if the Python extension is installed ).

5. Follow the on-screen menu prompts to interact with the database.

**Dependencies**

- Python 3
- `sqlite3` (Built-in standard library, no external installation required)

---

**Next Steps for You:**
Would you like me to review the `main.py` code snippet you provided earlier to ensure your Python and SQL logic fully matches the high standard of your written report?
