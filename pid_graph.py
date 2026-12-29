import matplotlib.pyplot as plt
import numpy as np

# PID Parameters
# Original
Kp_orig = 40
Ki_orig = 0.2
Kd_orig = 0.1

# Recommended
Kp_rec = 25
Ki_rec = 0.1
Kd_rec = 0.8

# Conditions
target_temp = 22
current_temp = 28
error = current_temp - target_temp  # 6°C

# Simulate temperature response over time
time = np.linspace(0, 60, 600)  # 60 seconds
dt = 0.1  # sampling time

# Initialize arrays
temp_orig = np.zeros_like(time)
temp_rec = np.zeros_like(time)
fan_speed_orig = np.zeros_like(time)
fan_speed_rec = np.zeros_like(time)

# Starting conditions
temp_orig[0] = current_temp
temp_rec[0] = current_temp
integral_orig = 0
integral_rec = 0
prev_error_orig = error
prev_error_rec = error

# Simulation parameters
cooling_rate = 0.5  # °C/s per 100% fan speed

for i in range(1, len(time)):
    # Original PID
    error_orig = target_temp - temp_orig[i-1]
    integral_orig += error_orig * dt
    derivative_orig = (error_orig - prev_error_orig) / dt
    fan_speed_orig[i] = Kp_orig * error_orig + Ki_orig * integral_orig + Kd_orig * derivative_orig
    fan_speed_orig[i] = np.clip(fan_speed_orig[i], 0, 1)
    temp_orig[i] = temp_orig[i-1] - fan_speed_orig[i] * cooling_rate * dt
    temp_orig[i] = np.clip(temp_orig[i], target_temp, 35)
    prev_error_orig = error_orig
    
    # Recommended PID
    error_rec = target_temp - temp_rec[i-1]
    integral_rec += error_rec * dt
    derivative_rec = (error_rec - prev_error_rec) / dt
    fan_speed_rec[i] = Kp_rec * error_rec + Ki_rec * integral_rec + Kd_rec * derivative_rec
    fan_speed_rec[i] = np.clip(fan_speed_rec[i], 0, 1)
    temp_rec[i] = temp_rec[i-1] - fan_speed_rec[i] * cooling_rate * dt
    temp_rec[i] = np.clip(temp_rec[i], target_temp, 35)
    prev_error_rec = error_rec

# Create figure with 2 subplots
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))

# Plot 1: Temperature Response
ax1.plot(time, temp_orig, 'r-', linewidth=2, label='Original (Kp=40, Ki=0.2, Kd=0.1)')
ax1.plot(time, temp_rec, 'b-', linewidth=2, label='Recommended (Kp=25, Ki=0.1, Kd=0.8)')
ax1.axhline(y=target_temp, color='g', linestyle='--', linewidth=2, label=f'Target: {target_temp}°C')
ax1.fill_between(time, target_temp, target_temp + 2, alpha=0.1, color='green', label='Safe zone (±2°C)')
ax1.set_xlabel('Time (seconds)', fontsize=11)
ax1.set_ylabel('Temperature (°C)', fontsize=11)
ax1.set_title('Electronics Cooling Response | Current: 28°C → Target: 22°C', fontsize=12, fontweight='bold')
ax1.grid(True, alpha=0.3)
ax1.legend(loc='upper right', fontsize=10)
ax1.set_ylim(20, 29)

# Plot 2: Fan Speed Response
ax2.plot(time, fan_speed_orig * 100, 'r-', linewidth=2, label='Original (Kp=40, Ki=0.2, Kd=0.1)')
ax2.plot(time, fan_speed_rec * 100, 'b-', linewidth=2, label='Recommended (Kp=25, Ki=0.1, Kd=0.8)')
ax2.axhline(y=50, color='orange', linestyle=':', alpha=0.5, label='50% speed')
ax2.set_xlabel('Time (seconds)', fontsize=11)
ax2.set_ylabel('Fan Speed (%)', fontsize=11)
ax2.set_title('Fan Speed Control - Notice Smoothness with Recommended Settings', fontsize=12, fontweight='bold')
ax2.grid(True, alpha=0.3)
ax2.legend(loc='upper right', fontsize=10)
ax2.set_ylim(0, 110)

plt.tight_layout()
plt.savefig('c:\\repos\\VCore3-400-OpenFront\\pid_comparison.png', dpi=150, bbox_inches='tight')
print("Graph saved to: c:\\repos\\VCore3-400-OpenFront\\pid_comparison.png")

# Print key metrics
print("\n=== PID COMPARISON METRICS ===")
print(f"\nOriginal Settings (Kp=40, Ki=0.2, Kd=0.1):")
print(f"  Time to reach 24°C: {time[np.argmax(temp_orig <= 24)]:.1f}s")
print(f"  Peak fan speed: {fan_speed_orig.max()*100:.1f}%")
print(f"  Avg fan speed: {fan_speed_orig[10:].mean()*100:.1f}%")
print(f"  Fan speed oscillation (std): {fan_speed_orig[10:].std()*100:.1f}%")

print(f"\nRecommended Settings (Kp=25, Ki=0.1, Kd=0.8):")
print(f"  Time to reach 24°C: {time[np.argmax(temp_rec <= 24)]:.1f}s")
print(f"  Peak fan speed: {fan_speed_rec.max()*100:.1f}%")
print(f"  Avg fan speed: {fan_speed_rec[10:].mean()*100:.1f}%")
print(f"  Fan speed oscillation (std): {fan_speed_rec[10:].std()*100:.1f}%")
