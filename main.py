import sqlite3
import random

class DBOperations:
    """
    Handles all database interactions defined for the Flight Management System.
    Includes methods for connecting, setup, seeding, and various CRUD operations.
    """

    def __init__(self, db_name="DBName.db"):
        self.db_name = db_name
        self.setup_tables()
        self.seed_data()

    def get_connection(self):
        """
        Establishes a connection to the SQLite database.
        Enforces foreign key constraints using PRAGMA.
        """
        try:
            conn = sqlite3.connect(self.db_name)
            # Enforce foreign key relationships
            conn.execute("PRAGMA foreign_keys = ON;")
            return conn
        except sqlite3.Error as e:
            print(f"Error connecting to database: {e}")
            return None

    def setup_tables(self):
        """
        Creates the necessary tables (Pilots, Destinations, Flights) if they do not exist.
        Defines Primary Keys and Foreign Keys as per requirements.
        """
        conn = self.get_connection()
        if not conn:
            return
        
        try:
            cursor = conn.cursor()
            
            # Create Pilots table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Pilots (
                    PilotID INTEGER PRIMARY KEY AUTOINCREMENT,
                    FirstName TEXT NOT NULL,
                    LastName TEXT NOT NULL,
                    LicenseNumber TEXT NOT NULL UNIQUE
                );
            """)

            # Create Destinations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Destinations (
                    DestinationID INTEGER PRIMARY KEY AUTOINCREMENT,
                    AirportCode TEXT NOT NULL UNIQUE,
                    City TEXT NOT NULL,
                    Country TEXT NOT NULL
                );
            """)

            # Create Flights table with Foreign Keys
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Flights (
                    FlightID INTEGER PRIMARY KEY AUTOINCREMENT,
                    FlightNumber TEXT NOT NULL,
                    Origin TEXT NOT NULL,
                    DestinationID INTEGER NOT NULL,
                    DepartureDate TEXT NOT NULL, 
                    DepartureTime TEXT NOT NULL,
                    Status TEXT NOT NULL,
                    PilotID INTEGER,
                    FOREIGN KEY (DestinationID) REFERENCES Destinations(DestinationID),
                    FOREIGN KEY (PilotID) REFERENCES Pilots(PilotID)
                );
            """)
            
            conn.commit()
            print("Database setup complete. Tables checked/created.")
        except sqlite3.Error as e:
            print(f"Database setup error: {e}")
        finally:
            conn.close()

    def seed_data(self):
        """
        Checks if tables are empty. If so, populates them with initial dummy data
        for testing purposes.
        """
        conn = self.get_connection()
        if not conn:
            return

        try:
            cursor = conn.cursor()
            
            # Check if Pilots table is empty
            cursor.execute("SELECT COUNT(*) FROM Pilots")
            if cursor.fetchone()[0] == 0:
                print("Seeding data...")
                
                # Seed Pilots
                pilots = [
                    ('John', 'Doe', 'LIC123'), ('Jane', 'Smith', 'LIC456'), ('Alice', 'Johnson', 'LIC789'),
                    ('Bob', 'Brown', 'LIC101'), ('Charlie', 'Davis', 'LIC202'), ('Diana', 'Miller', 'LIC303'),
                    ('Eve', 'Wilson', 'LIC404'), ('Frank', 'Moore', 'LIC505'), ('Grace', 'Taylor', 'LIC606'),
                    ('Hank', 'Anderson', 'LIC707')
                ]
                cursor.executemany("INSERT INTO Pilots (FirstName, LastName, LicenseNumber) VALUES (?, ?, ?)", pilots)
                
                # Seed Destinations
                destinations = [
                    ('LHR', 'London', 'UK'), ('JFK', 'New York', 'USA'), ('CDG', 'Paris', 'France'),
                    ('HND', 'Tokyo', 'Japan'), ('DXB', 'Dubai', 'UAE'), ('SYD', 'Sydney', 'Australia'),
                    ('SIN', 'Singapore', 'Singapore'), ('FRA', 'Frankfurt', 'Germany'), ('AMS', 'Amsterdam', 'Netherlands'),
                    ('LAX', 'Los Angeles', 'USA')
                ]
                cursor.executemany("INSERT INTO Destinations (AirportCode, City, Country) VALUES (?, ?, ?)", destinations)
                
                # Retrieve IDs for foreign key mapping
                cursor.execute("SELECT PilotID FROM Pilots")
                pilot_ids = [row[0] for row in cursor.fetchall()]
                
                cursor.execute("SELECT DestinationID FROM Destinations")
                dest_ids = [row[0] for row in cursor.fetchall()]

                # Seed Flights
                flights = []
                statuses = ['On Time', 'Delayed', 'Cancelled', 'Boarding']
                origins = ['Miami', 'Chicago', 'Toronto', 'Berlin', 'Madrid']
                
                for i in range(15):
                    flights.append((
                        f"FL{100+i}",
                        random.choice(origins),
                        random.choice(dest_ids),
                        f"2026-03-{10+i}",
                        f"{random.randint(0,23):02d}:{random.randint(0,59):02d}",
                        random.choice(statuses),
                        random.choice(pilot_ids)
                    ))
                
                cursor.executemany("""
                    INSERT INTO Flights (FlightNumber, Origin, DestinationID, DepartureDate, DepartureTime, Status, PilotID)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, flights)
                
                conn.commit()
                print("Data seeding complete.")
                
        except sqlite3.Error as e:
            print(f"Error seeding data: {e}")
        finally:
            conn.close()

    def add_new_flight(self):
        """
        Prompts user for flight details and inserts a new flight record.
        """
        print("\n--- Add New Flight ---")
        try:
            # Gather inputs
            flight_num = input("Enter Flight Number: ")
            origin = input("Enter Origin: ")
            
            # Show destinations to choose from as FK
            self.list_destinations()
            try:
                dest_id = int(input("Enter Destination ID: "))
            except ValueError:
                print("Invalid input for Destination ID.")
                return

            dep_date = input("Enter Departure Date (YYYY-MM-DD): ")
            dep_time = input("Enter Departure Time (HH:MM): ")
            status = input("Enter Status: ")
            
            # Show pilots to choose from as FK
            self.list_pilots()
            try:
                pilot_id = int(input("Enter Pilot ID (or 0 for none): "))
                if pilot_id == 0: pilot_id = None
            except ValueError:
                print("Invalid input for Pilot ID.")
                return

            conn = self.get_connection()
            if not conn:
                print("Failed to connect to the database.")
                return

            cursor = conn.cursor()
            sql = """
                INSERT INTO Flights (FlightNumber, Origin, DestinationID, DepartureDate, DepartureTime, Status, PilotID)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(sql, (flight_num, origin, dest_id, dep_date, dep_time, status, pilot_id))
            conn.commit()
            print("Flight added successfully.")
            conn.close()

        except sqlite3.Error as e:
            print(f"Error adding flight: {e}")

    def list_destinations(self):
        """Helper to list destinations for selection."""
        conn = self.get_connection()
        if not conn:
            return
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT DestinationID, City, AirportCode FROM Destinations")
            print("\nAvailable Destinations:")
            print(f"ID\tCity\tCode")
            for row in cursor.fetchall():
                print(f"{row[0]}\t{row[1]}\t({row[2]})")
        except sqlite3.Error as e:
            print(e)
        finally:
            conn.close()

    def list_pilots(self):
        """Helper to list pilots for selection."""
        conn = self.get_connection()
        if not conn:
            return
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT PilotID, FirstName, LastName FROM Pilots")
            print("\nAvailable Pilots:")
            print(f"ID\tName")
            for row in cursor.fetchall():
                print(f"{row[0]}\t{row[1]} {row[2]}")
        except sqlite3.Error as e:
            print(e)
        finally:
            conn.close()

    def view_flights_by_criteria(self):
        """
        Allows filtering flights by City, Status, or Date.
        Joins Tables to show readable names instead of IDs.
        """
        print("\n--- View Flights ---")
        print("1. Filter by Destination City")
        print("2. Filter by Status")
        print("3. Filter by Departure Date")
        
        try:
            choice = int(input("Choose filter criteria: "))
            conn = self.get_connection()
            if not conn:
                print("Failed to connect to the database.")
                return

            cursor = conn.cursor()
            
            # Base Query with JOINs
            sql = """
                SELECT f.FlightID, f.FlightNumber, f.Origin, d.City, f.DepartureDate, f.DepartureTime, f.Status, p.FirstName, p.LastName
                FROM Flights f
                LEFT JOIN Destinations d ON f.DestinationID = d.DestinationID
                LEFT JOIN Pilots p ON f.PilotID = p.PilotID
            """
            
            param = ()

            if choice == 1:
                city = input("Enter City Name: ")
                sql += " WHERE d.City LIKE ?"
                param = (f"%{city}%",)
            elif choice == 2:
                status = input("Enter Status: ")
                sql += " WHERE f.Status LIKE ?"
                param = (f"%{status}%",)
            elif choice == 3:
                date = input("Enter Date (YYYY-MM-DD): ")
                sql += " WHERE f.DepartureDate = ?"
                param = (date,)
            else:
                print("Invalid choice.")
                conn.close()
                return
            
            cursor.execute(sql, param)
            results = cursor.fetchall()
            
            if not results:
                print("No flights found matching criteria.")
            else:
                print(f"\nFound {len(results)} flights:")
                print(f"ID\tFlight#\tOrigin\tDestination\tDate\t\tTime\tStatus\t\tPilot")
                print("-" * 100)
                for row in results:
                    pilot_name = f"{row[7]} {row[8]}" if row[7] else "Unassigned"
                    print(f"{row[0]}\t{row[1]}\t{row[2]}\t{row[3]}\t\t{row[4]}\t{row[5]}\t{row[6]}\t\t{pilot_name}")

            conn.close()
        except ValueError:
            print("Invalid input.")
        except sqlite3.Error as e:
            print(f"Database error: {e}")

    def update_flight_info(self):
        """
        Updates DepartureTime or Status for a specific flight.
        """
        print("\n--- Update Flight Information ---")
        try:
            flight_id = int(input("Enter Flight ID to update: "))
            
            print("1. Update Departure Time")
            print("2. Update Status")
            choice = int(input("Choose update type: "))
            
            conn = self.get_connection()
            if not conn:
                print("Failed to connect to the database.")
                return

            cursor = conn.cursor()
            
            if choice == 1:
                new_time = input("Enter new Departure Time (HH:MM): ")
                cursor.execute("UPDATE Flights SET DepartureTime = ? WHERE FlightID = ?", (new_time, flight_id))
            elif choice == 2:
                new_status = input("Enter new Status: ")
                cursor.execute("UPDATE Flights SET Status = ? WHERE FlightID = ?", (new_status, flight_id))
            else:
                print("Invalid choice.")
                conn.close()
                return
                
            conn.commit()
            if cursor.rowcount > 0:
                print("Flight information updated.")
            else:
                print("Flight ID not found.")
            conn.close()
            
        except ValueError:
            print("Invalid input.")
        except sqlite3.Error as e:
            print(f"Database error: {e}")

    def assign_pilot_to_flight(self):
        """
        Assigns a specific Pilot to a specific Flight.
        """
        print("\n--- Assign Pilot to Flight ---")
        try:
            flight_id = int(input("Enter Flight ID: "))
            self.list_pilots()
            pilot_id = int(input("Enter Pilot ID to assign: "))
            
            conn = self.get_connection()
            if not conn:
                print("Failed to connect to the database.")
                return

            cursor = conn.cursor()
            
            # Using parameterised query
            cursor.execute("UPDATE Flights SET PilotID = ? WHERE FlightID = ?", (pilot_id, flight_id))
            conn.commit()
            
            if cursor.rowcount > 0:
                print(f"Pilot {pilot_id} assigned to Flight {flight_id}.")
            else:
                print("Flight ID not found.")
            conn.close()
        except ValueError:
            print("Invalid input.")
        except sqlite3.Error as e:
            print(f"Database error: {e}")

    def view_pilot_schedule(self):
        """
        Displays all flights assigned to a specific pilot.
        """
        print("\n--- Pilot Schedule ---")
        self.list_pilots()
        try:
            pilot_id = int(input("Enter Pilot ID to view schedule: "))
            
            conn = self.get_connection()
            if not conn:
                print("Failed to connect to the database.")
                return

            cursor = conn.cursor()
            
            sql = """
                SELECT f.FlightNumber, f.DepartureDate, f.DepartureTime, d.City, f.Status
                FROM Flights f
                JOIN Destinations d ON f.DestinationID = d.DestinationID
                WHERE f.PilotID = ?
                ORDER BY f.DepartureDate, f.DepartureTime
            """
            cursor.execute(sql, (pilot_id,))
            results = cursor.fetchall()
            
            if not results:
                print("No flights assigned to this pilot.")
            else:
                print(f"\nSchedule for Pilot ID {pilot_id}:")
                for row in results:
                    print(f"{row[0]}\t{row[1]} {row[2]}\tTo: {row[3]}\tStatus: {row[4]}")
            
            conn.close()
        except ValueError:
            print("Invalid ID.")
        except sqlite3.Error as e:
            print(f"Database error: {e}")

    def manage_destinations(self):
        """
        Sub-menu for viewing or updating destination details.
        """
        while True:
            print("\n--- Manage Destinations ---")
            print("1. View All Destinations")
            print("2. Update Destination City")
            print("3. Return to Main Menu")
            
            conn = None
            try:
                choice = int(input("Enter choice: "))
                
                if choice == 3:
                    break
                
                conn = self.get_connection()
                if not conn:
                    print("Failed to connect to the database.")
                    break

                cursor = conn.cursor()
                
                if choice == 1:
                    cursor.execute("SELECT * FROM Destinations")
                    print("\nID\tCode\tCity\tCountry")
                    for row in cursor.fetchall():
                        print(f"{row[0]}\t{row[1]}\t{row[2]}\t{row[3]}")
                        
                elif choice == 2:
                    self.list_destinations()
                    dest_id = int(input("Enter Destination ID to update: "))
                    new_city = input("Enter new City name: ")
                    
                    cursor.execute("UPDATE Destinations SET City = ? WHERE DestinationID = ?", (new_city, dest_id))
                    conn.commit()
                    print("Destination updated.")
                    
                else:
                    print("Invalid choice.")
                
            except ValueError:
                print("Invalid input.")
            except sqlite3.Error as e:
                print(f"Database error: {e}")
            finally:
                if conn:
                    conn.close()

    def generate_summary_reports(self):
        """
        Runs aggregation queries to generate summary reports.
        1. Count of flights per destination.
        2. Count of flights per pilot.
        """
        print("\n--- Summary Reports ---")
        conn = self.get_connection()
        if not conn:
            print("Failed to connect to the database.")
            return

        try:
            cursor = conn.cursor()
            
            print("\n[Report 1] Total Flights per Destination:")
            sql_dest = """
                SELECT d.City, COUNT(f.FlightID) as FlightCount
                FROM Destinations d
                LEFT JOIN Flights f ON d.DestinationID = f.DestinationID
                GROUP BY d.City
                ORDER BY FlightCount DESC
            """
            cursor.execute(sql_dest)
            for row in cursor.fetchall():
                print(f"{row[0]}: {row[1]} flights")
                
            print("\n[Report 2] Total Flights per Pilot:")
            sql_pilot = """
                SELECT p.FirstName, p.LastName, COUNT(f.FlightID) as FlightCount
                FROM Pilots p
                LEFT JOIN Flights f ON p.PilotID = f.PilotID
                GROUP BY p.PilotID
                ORDER BY FlightCount DESC
            """
            cursor.execute(sql_pilot)
            for row in cursor.fetchall():
                print(f"{row[0]} {row[1]}: {row[2]} flights")
                
        except sqlite3.Error as e:
            print(f"Error generating reports: {e}")
        finally:
            conn.close()

# Main Application Loop
def main():
    print("Initializing Flight Management System...")
    db = DBOperations()
    
    while True:
        print("\n" + "="*40)
        print(" FLIGHT MANAGEMENT SYSTEM MAIN MENU")
        print("="*40)
        print("1. Add a New Flight")
        print("2. View Flights by Criteria")
        print("3. Update Flight Information")
        print("4. Assign Pilot to Flight")
        print("5. View Pilot Schedule")
        print("6. Manage Destinations (View/Update)")
        print("7. View Summary Reports")
        print("8. Exit")
        
        try:
            choice = int(input("\nEnter your choice: "))
            
            if choice == 1:
                db.add_new_flight()
            elif choice == 2:
                db.view_flights_by_criteria()
            elif choice == 3:
                db.update_flight_info()
            elif choice == 4:
                db.assign_pilot_to_flight()
            elif choice == 5:
                db.view_pilot_schedule()
            elif choice == 6:
                db.manage_destinations()
            elif choice == 7:
                db.generate_summary_reports()
            elif choice == 8:
                print("Exiting application. Goodbye!")
                break
            else:
                print("Invalid choice. Please select 1-8.")
                
        except ValueError:
            print("Invalid input. Please enter a number.")
        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            break

if __name__ == "__main__":
    main()
