import time
import json
from flask import Flask, jsonify, render_template
from threading import Thread

# ----------------------------------------------------
# 1. FLASK SETUP
# ----------------------------------------------------
app = Flask(__name__, static_folder='static') # 'static' mappen är för CSS/JS

# ----------------------------------------------------
# 2. SIMULERAD RUTT OCH STATUSDATA
# ----------------------------------------------------
# Format: [Latitud, Longitud, Nästa Hållplats, Status, Linjeinformation]
SIMULATED_ROUTE = [
    [57.708870, 11.974560, "Startpunkt / Depån", "I TID", "Linje 505 mot Länsmanstorget"], # 0
    [57.709500, 11.972000, "Depåns Utfart", "I TID", "Linje 505 mot Länsmanstorget"],      # 1
    [57.712100, 11.968000, "Gamlestaden Torg", "I TID", "Linje 505 mot Länsmanstorget"],      # 2
    [57.713500, 11.965000, "Gamlestaden Torg", "NÄRMAR SIG HÅLLPLATS", "Linje 505 mot Länsmanstorget"], # 3
    [57.714000, 11.964500, "Gamlestaden Torg", "VID HÅLLPLATS / STÄNGD", "Linje 505 mot Länsmanstorget"], # 4
    [57.714000, 11.964500, "Gamlestaden Torg", "FÖRSENAD 1 MIN", "Linje 505 mot Länsmanstorget"], # 5 (Simulerad försening)
    [57.716000, 11.962000, "SKF", "FÖRSENAD 1 MIN", "Linje 505 mot Länsmanstorget"],        # 6
    [57.718500, 11.958000, "SKF", "I TID", "Linje 505 mot Länsmanstorget"],                 # 7
    [57.720000, 11.956000, "Slutpunkt / Depån", "SLUT PÅ TUR", "Ej i trafik"]                 # 8
]

# Variabler för att spåra bussens nuvarande tillstånd (Globalt)
current_index = 0
vehicle_state = {
    "lat": SIMULATED_ROUTE[0][0],
    "lon": SIMULATED_ROUTE[0][1],
    "next_stop": SIMULATED_ROUTE[0][2],
    "status": SIMULATED_ROUTE[0][3],
    "route_info": SIMULATED_ROUTE[0][4],
    "timestamp": time.time()
}

# ----------------------------------------------------
# 3. AGENTENS HUVUDLOGIK (SIMULERINGSLOOP)
# ----------------------------------------------------
def simulation_loop():
    """
    Körs i en bakgrundstråd. Uppdaterar bussens tillstånd var 3:e sekund
    genom att stega igenom den fördefinierade rutten.
    """
    global current_index, vehicle_state
    
    # Kör simuleringen i en oändlig loop
    while True:
        # Säkerställ att vi loopar runt när rutten är slut
        step_index = current_index % len(SIMULATED_ROUTE)
        next_step = SIMULATED_ROUTE[step_index]
        
        # Uppdatera det globala tillståndet (Vehicle Agent data)
        vehicle_state = {
            "lat": next_step[0],
            "lon": next_step[1],
            "next_stop": next_step[2],
            "status": next_step[3],
            "route_info": next_step[4],
            "timestamp": time.time()
        }
        
        print(f"[{time.strftime('%H:%M:%S')}] Steg {step_index}: {vehicle_state['next_stop']}, Status: {vehicle_state['status']}")
        
        # Gå till nästa steg
        current_index += 1
        
        # Vänta 3 sekunder innan nästa uppdatering (simulerar GPS-intervall)
        time.sleep(3)


# ----------------------------------------------------
# 4. FLASK WEB ENDPOINTS (API:er)
# ----------------------------------------------------

@app.route('/')
def serve_terminal_interface():
    """Serverar HTML-gränssnittet (Driver Terminal HMI)"""
    # Filen måste ligga i mappen 'templates'
    return render_template('index.html')

@app.route('/api/status')
def get_vehicle_status():
    """
    Denna endpoint anropas av JavaScript (i index.html) för att hämta
    bussens aktuella position och status.
    """
    # Returnerar det globala tillståndet som JSON
    return jsonify(vehicle_state)

# ----------------------------------------------------
# 5. STARTA SERVER OCH SIMULERING
# ----------------------------------------------------
if __name__ == '__main__':
    # Starta simuleringsloopen i en separat tråd så att webbservern kan hantera requests
    thread = Thread(target=simulation_loop, daemon=True) # daemon=True gör att tråden stängs med main-programmet
    thread.start()
    
    # Kör Flask-servern (Viktigt att använda 0.0.0.0 för Codespaces)
    print("\n--- Startar ITS4Mobility Vehicle Agent ---")
    print("Agentens logik körs i bakgrunden. Öppna webbgränssnittet i webbläsaren.\n")
    app.run(host='0.0.0.0', port=8080, debug=True)