import json
from datetime import datetime, timedelta
import random  # For simple recommendation simulation

class SmartLibrarySystem:
    def _init_(self):
        self.books = {}  # {isbn: {'title': str, 'author': str, 'genre': str, 'available': bool}}
        self.members = {}  # {member_id: {'name': str, 'email': str, 'borrowed': list of {'isbn': str, 'borrow_date': str, 'due_date': str}}}
        self.next_book_isbn = 1000
        self.next_member_id = 1000
        self.load_data()

    def save_data(self):
        """Save data to JSON files for persistence."""
        with open('books.json', 'w') as f:
            json.dump(self.books, f, indent=4)
        with open('members.json', 'w') as f:
            json.dump(self.members, f, indent=4)

    def load_data(self):
        """Load data from JSON files."""
        try:
            with open('books.json', 'r') as f:
                self.books = json.load(f)
                self.next_book_isbn = max(int(k) for k in self.books.keys()) + 1 if self.books else 1000
        except FileNotFoundError:
            pass
        try:
            with open('members.json', 'r') as f:
                self.members = json.load(f)
                self.next_member_id = max(int(k) for k in self.members.keys()) + 1 if self.members else 1000
        except FileNotFoundError:
            pass

    def add_book(self, title, author, genre):
        """Add a new book."""
        isbn = str(self.next_book_isbn)
        self.books[isbn] = {
            'title': title,
            'author': author,
            'genre': genre,
            'available': True
        }
        self.next_book_isbn += 1
        self.save_data()
        print(f"Book '{title}' added with ISBN: {isbn}")

    def add_member(self, name, email):
        """Register a new member."""
        member_id = str(self.next_member_id)
        self.members[member_id] = {
            'name': name,
            'email': email,
            'borrowed': []
        }
        self.next_member_id += 1
        self.save_data()
        print(f"Member '{name}' registered with ID: {member_id}")

    def search_books(self, query):
        """Smart search: Find books by title, author, or genre (case-insensitive)."""
        results = []
        query_lower = query.lower()
        for isbn, details in self.books.items():
            if (query_lower in details['title'].lower() or
                query_lower in details['author'].lower() or
                query_lower in details['genre'].lower()):
                status = "Available" if details['available'] else "Borrowed"
                results.append(f"ISBN: {isbn}, Title: {details['title']}, Author: {details['author']}, Genre: {details['genre']}, Status: {status}")
        if results:
            print("\n--- Search Results ---")
            for result in results:
                print(result)
        else:
            print("No books found matching your query.")

    def borrow_book(self, member_id, isbn):
        """Borrow a book if available. Sets due date (14 days from now)."""
        if member_id not in self.members:
            print("Member ID not found.")
            return
        if isbn not in self.books:
            print("ISBN not found.")
            return
        if not self.books[isbn]['available']:
            print("Book is currently borrowed.")
            return
        
        borrow_date = datetime.now().strftime("%Y-%m-%d")
        due_date = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")
        self.books[isbn]['available'] = False
        self.members[member_id]['borrowed'].append({
            'isbn': isbn,
            'borrow_date': borrow_date,
            'due_date': due_date
        })
        self.save_data()
        print(f"Book borrowed successfully. Due date: {due_date}")

    def return_book(self, member_id, isbn):
        """Return a borrowed book and check for overdue."""
        if member_id not in self.members:
            print("Member ID not found.")
            return
        member = self.members[member_id]
        for loan in member['borrowed']:
            if loan['isbn'] == isbn:
                self.books[isbn]['available'] = True
                member['borrowed'].remove(loan)
                return_date = datetime.now().strftime("%Y-%m-%d")
                due_date = datetime.strptime(loan['due_date'], "%Y-%m-%d")
                if datetime.now() > due_date:
                    overdue_days = (datetime.now() - due_date).days
                    print(f"Book returned. It was {overdue_days} days overdue. Fine: ${overdue_days * 1.0:.2f}")
                else:
                    print("Book returned on time. Thank you!")
                self.save_data()
                return
        print("Book not found in member's borrowed list.")

    def view_overdue_books(self):
        """Smart feature: List all overdue loans."""
        overdue = []
        today = datetime.now()
        for member_id, member in self.members.items():
            for loan in member['borrowed']:
                due_date = datetime.strptime(loan['due_date'], "%Y-%m-%d")
                if today > due_date:
                    book = self.books[loan['isbn']]
                    overdue.append(f"Member ID: {member_id} ({member['name']}), Book: {book['title']}, Due: {loan['due_date']}, Overdue: {(today - due_date).days} days")
        if overdue:
            print("\n--- Overdue Books ---")
            for item in overdue:
                print(item)
        else:
            print("No overdue books.")

    def recommend_books(self, member_id):
        """Simple smart recommendation: Suggest available books in genres the member has borrowed before."""
        if member_id not in self.members:
            print("Member ID not found.")
            return
        member = self.members[member_id]
        if not member['borrowed']:
            print("No borrowing history. Browse books manually.")
            return
        
        # Get genres from past borrows
        borrowed_genres = set()
        for loan in member['borrowed']:
            book = self.books[loan['isbn']]
            borrowed_genres.add(book['genre'])
        
        recommendations = []
        for isbn, book in self.books.items():
            if book['available'] and book['genre'] in borrowed_genres and isbn not in [loan['isbn'] for loan in member['borrowed']]:
                recommendations.append(f"ISBN: {isbn}, Title: {book['title']}, Genre: {book['genre']}")
        
        if recommendations:
            print("\n--- Recommendations Based on Your Genres ---")
            # Shuffle for variety
            random.shuffle(recommendations)
            for rec in recommendations[:3]:  # Top 3
                print(rec)
        else:
            print("No recommendations available right now.")

    def view_books(self):
        """Display all books."""
        if not self.books:
            print("No books in the library.")
            return
        print("\n--- All Books ---")
        for isbn, details in self.books.items():
            status = "Available" if details['available'] else "Borrowed"
            print(f"ISBN: {isbn}, Title: {details['title']}, Author: {details['author']}, Genre: {details['genre']}, Status: {status}")

    def view_members(self):
        """Display all members and their borrowed books."""
        if not self.members:
            print("No members registered.")
            return
        print("\n--- Members ---")
        for mid, details in self.members.items():
            borrowed_count = len(details['borrowed'])
            print(f"ID: {mid}, Name: {details['name']}, Email: {details['email']}, Borrowed Books: {borrowed_count}")
            if borrowed_count > 0:
                for loan in details['borrowed']:
                    book = self.books[loan['isbn']]
                    print(f"  - {book['title']} (Due: {loan['due_date']})")

def main():
    library = SmartLibrarySystem()
    while True:
        print("\n--- Smart Library Management System ---")
        print("1. Add Book")
        print("2. Add Member")
        print("3. Search Books")
        print("4. Borrow Book")
        print("5. Return Book")
        print("6. View All Books")
        print("7. View Members")
        print("8. View Overdue Books")
        print("9. Get Recommendations (for a member)")
        print("10. Exit")
        
        choice = input("Enter your choice (1-10): ").strip()
        
        if choice == '1':
            title = input("Title: ").strip()
            author = input("Author: ").strip()
            genre = input("Genre: ").strip()
            library.add_book(title, author, genre)
        
        elif choice == '2':
            name = input("Name: ").strip()
            email = input("Email: ").strip()
            library.add_member(name, email)
        
        elif choice == '3':
            query = input("Search query (title/author/genre): ").strip()
            library.search_books(query)
        
        elif choice == '4':
            member_id = input("Member ID: ").strip()
            isbn = input("ISBN: ").strip()
            library.borrow_book(member_id, isbn)
        
        elif choice == '5':
            member_id = input("Member ID: ").strip()
            isbn = input("ISBN: ").strip()
            library.return_book(member_id, isbn)
        
        elif choice == '6':
            library.view_books()
        
        elif choice == '7':
            library.view_members()
        
        elif choice == '8':
            library.view_overdue_books()
        
        elif choice == '9':
            member_id = input("Member ID: ").strip()
            library.recommend_books(member_id)
        
        elif choice == '10':
            print("Thank you for using the Smart Library System!")
            break
        
        else:
            print("Invalid choice. Try again.")

if _name_ == "_main_":
    main()