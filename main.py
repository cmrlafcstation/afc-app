import json
import requests
from kivy.app import App
from datetime import datetime
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView


class AFCApp(App):

    def build(self):

        # -------------------------
        # Station Master
        # -------------------------
        self.station_data = {
            "Zone 1": (
                "SSI - EKKATTUTHANGAL",
                "SAN - ASHOK NAGAR",
                "SVA - VADAPALANI",
                "SAR - ARUMBAKKAM",
                "SCM - CMBT",
                "SKO - KOYAMBEDU",
                "STI - THIRUMANGALAM",
                "SAT - ANNA NAGAR TOWER",
                "SAE - ANNA NAGAR EAST",
                "SSN - SHENOY NAGAR",
                "SPC - PACHIAPPAS COLLEGE",
                "SKM - KILPAUK",
                "SNP - NEHRU PARK",
                "SEG - EGMORE",
                "SMM - ST THOMAS MOUNT"
            ),
            "Zone 2": (
                "SAP - AIRPORT",
                "SME - MEENAMBAKKAM",
                "SOT - NANGANALLUR ROAD",
                "SAL - ALANDUR",
                "SGU - GUINDY",
                "SLM - LITTLE MOUNT",
                "SSA - SAIDAPET",
                "SCR - NANDANAM",
                "STE - THENAMPET",
                "SGM - AG DMS",
                "STL - THOUSAND LIGHT",
                "SLI - LIC",
                "SGE - GOVERNMENT ESTATE"
            ),
            "Zone 3": (
                "SCC - CENTRAL",
                "SHC - HIGH COURT",
                "SMA - MANNADI",
                "SWA - WASHERMENPET",
                "STC - THYAGARAYA COLLEGE",
                "STR - TONDIARPET",
                "SNW - NEW WASHERMENPET",
                "STG - TOLL GATE",
                "SKP - KALADIPET",
                "STT - THIRUVOTRIYUR THERADI",
                "STV - THIRUVOTRIYUR",
                "SWN - WIMCO NAGAR",
                "SWD - WIMCO NAGAR DEPOT"
            )
        }

        # -------------------------
        # Equipment Master
        # -------------------------
        self.equipment_data = {
            "NCMC": (
                "Printer",
                "EDC Device",
                "EDC Base",
                "POS Device",
                "Ticket Reader",
                "Cash Counter",
                "Scanner",
                "Charger"
            ),
            "PQR": (
                "Touch Display",
                "QR Printer",
                "QR Scanner",
                "Cash Counter"
            ),
            "AG Gate": (
                "Gear",
                "Flap",
                "FEIG Reader",
                "Motor",
                "Raspberry Pi"
            ),
            "Parking": (
                "Evolute Device",
                "Charger"
            )
        }

        root = ScrollView()

        layout = GridLayout(cols=1, spacing=10, padding=10, size_hint_y=None)
        layout.bind(minimum_height=layout.setter('height'))

        layout.add_widget(Label(text="AFC Fault Management System", size_hint_y=None, height=50))

        # ---------------- Zone ----------------
        layout.add_widget(Label(text="Zone", size_hint_y=None, height=30))
        self.zone = Spinner(
            text="Select Zone",
            values=("Zone 1", "Zone 2", "Zone 3"),
            size_hint_y=None,
            height=45
        )
        self.zone.bind(text=self.update_station)
        layout.add_widget(self.zone)

        # ---------------- Station ----------------
        layout.add_widget(Label(text="Station", size_hint_y=None, height=30))
        self.station = Spinner(
            text="Select Station",
            values=(),
            size_hint_y=None,
            height=45
        )
        layout.add_widget(self.station)

        # ---------------- Equipment Type ----------------
        layout.add_widget(Label(text="Equipment Type", size_hint_y=None, height=30))
        self.equipment_type = Spinner(
            text="Select Type",
            values=("NCMC", "PQR", "AG Gate", "Parking"),
            size_hint_y=None,
            height=45
        )
        self.equipment_type.bind(text=self.update_equipment)
        layout.add_widget(self.equipment_type)

        # ---------------- Equipment Name ----------------
        layout.add_widget(Label(text="Equipment Name", size_hint_y=None, height=30))
        self.equipment_name = Spinner(
            text="Select Equipment",
            values=(),
            size_hint_y=None,
            height=45
        )
        layout.add_widget(self.equipment_name)

        # ---------------- Inputs ----------------
        self.fault_description = TextInput(hint_text="Fault Description",
                                            size_hint_y=None, height=45)
        layout.add_widget(self.fault_description)

        self.actual_issue = TextInput(hint_text="Actual Issue",
                                      size_hint_y=None, height=80)
        layout.add_widget(self.actual_issue)

        self.action_taken = TextInput(hint_text="Action Taken",
                                      size_hint_y=None, height=80)
        layout.add_widget(self.action_taken)

        # ---------------- Status ----------------
        self.status = Spinner(
            text="Open",
            values=("Open", "Pending", "Closed"),
            size_hint_y=None,
            height=45
        )
        layout.add_widget(self.status)

        self.remark = TextInput(hint_text="Remark",
                                size_hint_y=None, height=80)
        layout.add_widget(self.remark)

        # ---------------- Submit ----------------
        btn = Button(text="SUBMIT", size_hint_y=None, height=50)
        btn.bind(on_press=self.submit_form)
        layout.add_widget(btn)

        root.add_widget(layout)
        return root

    # -------------------------
    # Zone -> Station
    # -------------------------
    def update_station(self, spinner, text):
        self.station.values = self.station_data.get(text, ())
        if self.station.values:
            self.station.text = self.station.values[0]

    # -------------------------
    # Equipment -> Name
    # -------------------------
    def update_equipment(self, spinner, text):
        self.equipment_name.values = self.equipment_data.get(text, ())
        if self.equipment_name.values:
            self.equipment_name.text = self.equipment_name.values[0]

    # -------------------------
    # Submit Form
    # -------------------------
    def submit_form(self, instance):

        url = "https://script.google.com/macros/s/AKfycbzPnIsx4S3P1vKCRgcncp-OpZPzoQvXeYNB2nYYhIp7DTunIjIy6aVjHRuGk-QWcWTgdg/exec"

        date = datetime.now().strftime("%d-%m-%Y")
        reported_time = datetime.now().strftime("%H:%M")

        station_parts = self.station.text.split(" - ")
        station_code = station_parts[0] if len(station_parts) > 0 else ""
        station_name = station_parts[1] if len(station_parts) > 1 else ""

        ticket_id = f"{datetime.now().strftime('%Y/%m/%d')}/{station_code}/1"

        data = {
            "ticket_id": ticket_id,
            "date": date,
            "time": reported_time,
            "zone": self.zone.text,
            "station_code": station_code,
            "station_name": station_name,
            "equipment_type": self.equipment_type.text,
            "equipment_name": self.equipment_name.text,
            "fault": self.fault_description.text,
            "issue": self.actual_issue.text,
            "action": self.action_taken.text,
            "status": self.status.text,
            "remark": self.remark.text
        }

        try:
            res = requests.post(url, data=json.dumps(data))
            print("✔ Response:", res.text)

            # ---------------- AUTO CLEAR FORM ----------------
            self.zone.text = "Select Zone"
            self.station.text = "Select Station"
            self.equipment_type.text = "Select Type"
            self.equipment_name.text = "Select Equipment"

            self.fault_description.text = ""
            self.actual_issue.text = ""
            self.action_taken.text = ""
            self.remark.text = ""

            self.status.text = "Open"

            print("✔ Form cleared successfully")

        except Exception as e:
            print("❌ Error:", e)


AFCApp().run()