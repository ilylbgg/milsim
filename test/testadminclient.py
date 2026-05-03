import requests
import customtkinter as ctk

class TestClient(ctk.CTk):
# 1. make a ui with "event" textbox and "submit" button
# 2 . when submit button is clicked, send the event to the server using POST request
# 3. also add a "get events" button that fetches the list of events from the server and displays them in a listbox
    def __init__(self):
        super().__init__()

        self.title("Test Client")
        self.geometry("400x300")

        self.event_entry = ctk.CTkEntry(self, placeholder_text="Enter event")
        self.event_entry.pack(pady=10)

        self.submit_button = ctk.CTkButton(self, text="Submit", command=self.submit_event)
        self.submit_button.pack(pady=10)

        self.get_events_button = ctk.CTkButton(self, text="Get Events", command=self.get_events)
        self.get_events_button.pack(pady=10)

        self.events_listbox = ctk.CTkTextbox(self)
        self.events_listbox.pack(pady=10, expand=True)

    def submit_event(self):
        event_data = {"event": self.event_entry.get()}
        response = requests.post("http://localhost:5000/new_event", json=event_data)
        if response.status_code == 200:
            print("Event submitted successfully!")
            self.event_entry.delete(0, ctk.END)
        else:
            print("Failed to submit event.")

    def get_events(self):
        response = requests.get("http://localhost:5000/events")
        if response.status_code == 200:
            events = response.json()
            self.events_listbox.delete(1.0, ctk.END)  # Clear the textbox before adding new events
            for event in events:
                self.events_listbox.insert(ctk.END, f'- {event["event"]}\n')
        else:
            print("Failed to fetch events.")

if __name__ == "__main__":
    app = TestClient()
    app.mainloop()