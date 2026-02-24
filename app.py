import streamlit as st
import time
import pandas as pd

from packet_sniffer import (
    start_sniffing,
    get_traffic_data,
    get_blocked_ips,
    get_packet_rate,
    get_blockchain_logs
)

st.set_page_config(layout="wide")

st.title("🛡 AI-Based Intrusion Detection & Prevention System")
st.caption("Real-Time Detection with Live Packet Capture + Blockchain Logging")

INTERFACE = "\\Device\\NPF_{7DA17A9E-C149-4F3F-A661-19CC2D16987F}"

# -----------------------------
# Start Sniffer Once
# -----------------------------
if "started" not in st.session_state:
    start_sniffing(INTERFACE)
    st.session_state.started = True
    st.session_state.history = []
    st.session_state.last_attack_count = 0

traffic = get_traffic_data()
rate = get_packet_rate()
blocked = get_blocked_ips()

normal = traffic["Normal"]
attack = traffic["Attack"]

# -----------------------------
# 🔊 PROFESSIONAL ALERT SOUND
# -----------------------------
def play_alert_sound(level="normal"):
    if level == "critical":
        # Louder dramatic alert
        sound_script = """
        <script>
        var context = new (window.AudioContext || window.webkitAudioContext)();

        function beep(freq, duration, delay){
            var oscillator = context.createOscillator();
            var gainNode = context.createGain();

            oscillator.type = "square";
            oscillator.frequency.value = freq;

            oscillator.connect(gainNode);
            gainNode.connect(context.destination);

            oscillator.start(context.currentTime + delay);
            oscillator.stop(context.currentTime + delay + duration);
        }

        beep(1200, 0.3, 0);
        beep(800, 0.3, 0.35);
        beep(1200, 0.3, 0.7);
        </script>
        """
    else:
        # Short professional security beep
        sound_script = """
        <script>
        var context = new (window.AudioContext || window.webkitAudioContext)();
        var oscillator = context.createOscillator();
        var gainNode = context.createGain();

        oscillator.type = "sawtooth";
        oscillator.frequency.setValueAtTime(900, context.currentTime);

        oscillator.connect(gainNode);
        gainNode.connect(context.destination);

        oscillator.start();
        gainNode.gain.exponentialRampToValueAtTime(
            0.00001, context.currentTime + 0.4
        );
        oscillator.stop(context.currentTime + 0.4);
        </script>
        """

    st.markdown(sound_script, unsafe_allow_html=True)


# -----------------------------
# Threat Level Logic
# -----------------------------
total = normal + attack

if total == 0:
    threat = "🟢 LOW"
    threat_level = "low"
else:
    ratio = attack / total
    if ratio > 0.6:
        threat = "🔴 CRITICAL"
        threat_level = "critical"
    elif ratio > 0.3:
        threat = "🟠 HIGH"
        threat_level = "high"
    elif ratio > 0.1:
        threat = "🟡 MEDIUM"
        threat_level = "medium"
    else:
        threat = "🟢 LOW"
        threat_level = "low"

# -----------------------------
# Play Sound Only On New Attack
# -----------------------------
if attack > st.session_state.last_attack_count:
    if threat_level == "critical":
        play_alert_sound("critical")
    else:
        play_alert_sound("normal")

st.session_state.last_attack_count = attack

# -----------------------------
# Metrics Row
# -----------------------------
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Normal Traffic", normal)

with col2:
    st.metric("Attack Traffic", attack)

with col3:
    st.metric("Packet Rate (pkt/sec)", rate)

with col4:
    st.metric("Threat Level", threat)

# -----------------------------
# Save History
# -----------------------------
st.session_state.history.append({
    "Normal": normal,
    "Attack": attack
})

st.session_state.history = st.session_state.history[-30:]

df = pd.DataFrame(st.session_state.history)

# -----------------------------
# Charts
# -----------------------------
st.subheader("📈 Live Traffic Trend")
st.line_chart(df)

# -----------------------------
# Blocked IP Table
# -----------------------------
st.subheader("🚫 Blocked IP Addresses")

if blocked:
    st.table(pd.DataFrame(blocked, columns=["Blocked IP"]))
else:
    st.write("No blocked IPs yet.")

# -----------------------------
# Blockchain Logs
# -----------------------------
st.subheader("🔗 Blockchain Logs")

logs = get_blockchain_logs()
st.text_area("Log Output", logs, height=200)

if st.button("Export Logs to File"):
    with open("blockchain_logs.txt", "w") as f:
        f.write(logs)
    st.success("Logs exported successfully!")

# -----------------------------
# Auto Refresh
# -----------------------------
time.sleep(2)
st.rerun()