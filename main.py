from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
import socket
import concurrent.futures
import threading
import requests
import glob
import os
import struct

class CyberToolkitApp(App):
    def build(self):
        self.title = "Cyber Security Toolkit"
        layout = BoxLayout(orientation='vertical', padding=15, spacing=10)

        # Title
        layout.add_widget(Label(text="MY CYBER SECURITY TOOLKIT", font_size='20sp', bold=True, size_hint_y=None, height=40, color=(0, 1, 0, 1)))

        # Target Input
        self.target_input = TextInput(hint_text="Enter IP or URL (e.g. 192.168.0.1 or scanme.nmap.org)", multiline=False, size_hint_y=None, height=45)
        layout.add_widget(self.target_input)

        # Buttons Layout
        btn_layout = BoxLayout(orientation='horizontal', spacing=8, size_hint_y=None, height=50)
        
        btn_scan = Button(text="1. Port Scan", background_color=(0.1, 0.5, 0.8, 1), bold=True)
        btn_scan.bind(on_press=self.start_port_scan)
        
        btn_vuln = Button(text="2. Vuln Check", background_color=(0.8, 0.4, 0.1, 1), bold=True)
        btn_vuln.bind(on_press=self.start_vuln_scan)
        
        btn_pcap = Button(text="3. PCAP Info", background_color=(0.2, 0.7, 0.3, 1), bold=True)
        btn_pcap.bind(on_press=self.start_pcap_scan)

        btn_layout.add_widget(btn_scan)
        btn_layout.add_widget(btn_vuln)
        btn_layout.add_widget(btn_pcap)
        layout.add_widget(btn_layout)

        # Output Area
        scroll = ScrollView(size_hint=(1, 1))
        self.output_label = Label(text="Ready! Select a tool above...\n", size_hint_y=None, halign='left', valign='top', padding=(10, 10))
        self.output_label.bind(texture_size=self.output_label.setter('size'))
        self.output_label.bind(width=lambda *x: setattr(self.output_label, 'text_size', (self.output_label.width, None)))
        scroll.add_widget(self.output_label)
        layout.add_widget(scroll)

        return layout

    def log(self, text):
        Clock.schedule_once(lambda dt: setattr(self.output_label, 'text', self.output_label.text + text + "\n"))

    def clear_log(self, header):
        self.output_label.text = f"=== {header} ===\n"

    # 1. Port Scanner
    def start_port_scan(self, instance):
        target = self.target_input.text.strip().replace("http://", "").replace("https://", "").split("/")[0]
        if not target:
            self.clear_log("ERROR")
            self.log("[!] Please enter a Target IP or Domain first.")
            return
        self.clear_log(f"PORT SCAN: {target}")
        threading.Thread(target=self.run_port_scan, args=(target,), daemon=True).start()

    def run_port_scan(self, target):
        try:
            ip = socket.gethostbyname(target)
            self.log(f"[*] Target IP: {ip} (Scanning 1-1024)...")
        except:
            self.log("[!] Invalid Domain or IP.")
            return

        def check_port(port):
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(1.2)
                if s.connect_ex((ip, port)) == 0:
                    self.log(f"  [+] Port {port} : OPEN")
                s.close()
            except:
                pass

        with concurrent.futures.ThreadPoolExecutor(max_workers=50) as ex:
            ex.map(check_port, range(1, 1025))
        self.log("[*] Port Scan Completed!")

    # 2. Vulnerability Scanner
    def start_vuln_scan(self, instance):
        url = self.target_input.text.strip()
        if not url:
            self.clear_log("ERROR")
            self.log("[!] Please enter a Target URL first.")
            return
        if not url.startswith("http"):
            url = "http://" + url
        self.clear_log(f"VULN CHECK: {url}")
        threading.Thread(target=self.run_vuln_scan, args=(url,), daemon=True).start()

    def run_vuln_scan(self, url):
        try:
            res = requests.get(url, timeout=10)
            headers = res.headers
            self.log(f"[i] Server: {headers.get('Server', 'Hidden')}")
            sec_headers = ["X-Frame-Options", "X-Content-Type-Options", "Strict-Transport-Security", "Content-Security-Policy"]
            for h in sec_headers:
                if h not in headers:
                    self.log(f"  [!] MISSING: {h}")
                else:
                    self.log(f"  [+] PRESENT: {h}")
            self.log("[*] Vulnerability Check Completed!")
        except Exception as e:
            self.log(f"[!] Error: {e}")

    # 3. PCAP Analyzer (Lightweight Pure Python)
    def start_pcap_scan(self, instance):
        self.clear_log("PCAP TRAFFIC ANALYZER")
        threading.Thread(target=self.run_pcap_scan, daemon=True).start()

    def run_pcap_scan(self):
        pcap_files = glob.glob('/sdcard/Download/PCAPdroid/*.pcap')
        if not pcap_files:
            self.log("[!] No .pcap file found in Download/PCAPdroid folder!")
            return
        latest = max(pcap_files, key=os.path.getctime)
        size_kb = os.path.getsize(latest) / 1024
        self.log(f"[*] File: {os.path.basename(latest)}")
        self.log(f"[*] Size: {size_kb:.2f} KB")
        
        # Count packets from standard PCAP header
        try:
            with open(latest, 'rb') as f:
                f.read(24) # Skip global header
                count = 0
                while True:
                    pkt_hdr = f.read(16)
                    if len(pkt_hdr) < 16:
                        break
                    incl_len = struct.unpack('I', pkt_hdr[8:12])[0]
                    f.seek(incl_len, 1)
                    count += 1
            self.log(f"[+] Total Packets Captured: {count}")
            self.log("[*] Analysis Completed!")
        except Exception as e:
            self.log(f"[!] Read Error: {e}")

if __name__ == '__main__':
    CyberToolkitApp().run()
