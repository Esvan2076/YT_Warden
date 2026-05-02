import ctypes
import os

def is_admin():
    return ctypes.windll.shell32.IsUserAnAdmin()

def restart_network():
    print("Flushing DNS and restarting network adapter...")
    os.system("ipconfig /flushdns >nul")
    os.system('powershell -Command "Restart-NetAdapter -Name * -Confirm:$false" >nul')