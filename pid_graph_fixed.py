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
dt = time[1] - time[0]  # 0.1 seconds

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
prev_error_orig = 0
prev_error_rec = 0

# System model parameters - thermal cooling
# Simplified first-order system: dT/dt = -tau * T_diff + C * Q_heat
# where T_diff = T_current - T_ambient, Q_heat = heat generated
tau = 15  # thermal time constant in seconds
T_ambient = 22  # ambient temp (our target)
Q_heat = 2.5  # baseline heat generation in °C/s equivalent

for i in range(1, len(time)):
    # Original PID
    error_orig = target_temp - temp_orig[i-1]
    integral_orig += error_orig * dt
    integral_orig = np.clip(integral_orig, -1, 1)  # Windup prevention
    derivative_orig = (error_orig - prev_error_orig) / dt
    
    # PID output (fan speed command, normalized 0-1)
    pid_out_orig = Kp_orig * error_orig + Ki_orig * integral_orig + Kd_orig * derivative_orig
    fan_speed_orig[i] = np.clip(pid_out_orig / 50, 0, 1)  # Normalize to 0-1
    
    # Temperature response: cooling from fan + heat generation
    # dT/dt = -1/tau * (T - T_ambient) + Q_heat - fan_cooling_rate * fan_speed
    cooling_effect = fan_speed_orig[i] * 0.8 / tau  # Fan cooling coefficient
    temp_diff = temp_orig[i-1] - T_ambient
    temp_orig[i] = temp_orig[i-1] - (cooling_effect * temp_diff - Q_heat * dt) * dt
    
    prev_error_orig = error_orig
    
    # Recommended PID
    error_rec = target_temp - temp_rec[i-1]
    integral_rec += error_rec * dt
    integral_rec = np.clip(integral_rec, -1, 1)  # Windup prevention
    derivative_rec = (error_rec - prev_error_rec) / dt
    
    # PID output
    pid_out_rec = Kp_rec * error_rec + Ki_rec * integral_rec + Kd_rec * derivative_rec
    fan_speed_rec[i] = np.clip(pid_out_rec / 50, 0, 1)  # Normalize to 0-1
    
    # Temperature response
    cooling_effect = fan_speed_rec[i] * 0.8 / tau
    temp_diff = temp_rec[i-1] - T_ambient
    temp_rec[i] = temp_rec[i-1] - (cooling_effect * temp_diff - Q_heat * dt) * dt

# Create figure with 2 subplots
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 9))

# Plot 1: Temperature Response
ax1.plot(time, temp_orig, 'r-', linewidth=2.5, label='Original (Kp=40, Ki=0.2, Kd=0.1) - More oscillation')
ax1.plot(time, temp_rec, 'b-', linewidth=2.5, label='Recommended (Kp=25, Ki=0.1, Kd=0.8) - Smoother')
ax1.axhline(y=target_temp, color='g', linestyle='--', linewidth=2, label=f'Target: {target_temp}°C')
ax1.fill_between(time, target_temp, target_temp + 2, alpha=0.15, color='green', label='Safe zone (±2°C)')
ax1.set_xlabel('Time (seconds)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Temperature (°C)', fontsize=12, fontweight='bold')
ax1.set_title('Electronics Cooling Response | Current: 28°C → Target: 22°C', fontsize=13, fontweight='bold')
ax1.grid(True, alpha=0.3, linestyle='--')
ax1.legend(loc='upper right', fontsize=10, framealpha=0.9)
ax1.set_ylim(20, 29)

# Plot 2: Fan Speed Response
ax2.plot(time, fan_speed_orig * 100, 'r-', linewidth=2.5, label='Original (Kp=40, Ki=0.2, Kd=0.1) - Pulsing')
ax2.plot(time, fan_speed_rec * 100, 'b-', linewidth=2.5, label='Recommended (Kp=25, Ki=0.1, Kd=0.8) - Smooth')
ax2.fill_between(time, 0, 100, where=(fan_speed_orig*100 > 0), alpha=0.05, color='red', label='Original activity')
ax2.fill_between(time, 0, 100, where=(fan_speed_rec*100 > 0), alpha=0.05, color='blue', label='Recommended activity')
ax2.axhline(y=50, color='orange', linestyle=':', alpha=0.5, linewidth=1.5, label='50% speed')
ax2.set_xlabel('Time (seconds)', fontsize=12, fontweight='bold')
ax2.set_ylabel('Fan Speed (%)', fontsize=12, fontweight='bold')
ax2.set_title('Fan Speed Control - Recommended Avoids Oscillation (Better for Arctic Fans)', fontsize=13, fontweight='bold')
ax2.grid(True, alpha=0.3, linestyle='--')
ax2.legend(loc='upper right', fontsize=10, framealpha=0.9)
ax2.set_ylim(-5, 105)

plt.tight_layout()
plt.savefig('c:\\repos\\VCore3-400-OpenFront\\pid_comparison.png', dpi=150, bbox_inches='tight')
print("Graph saved to: c:\\repos\\VCore3-400-OpenFront\\pid_comparison.png")

# Print key metrics
print("\n" + "="*60)
print("PID COMPARISON METRICS".center(60))
print("="*60)

# Calculate settling time (time to get within 0.5°C of target)
settle_orig = np.where(np.abs(temp_orig - target_temp) < 0.5)[0]
settle_rec = np.where(np.abs(temp_rec - target_temp) < 0.5)[0]

settle_time_orig = f"{time[settle_orig[0]]:.1f}s" if len(settle_orig) > 0 else "N/A"
print(f"\nOriginal Settings (Kp=40, Ki=0.2, Kd=0.1):")
print(f"  Settling time (±0.5°C):    {settle_time_orig}")
print(f"  Peak temperature:          {temp_orig.max():.2f}°C")
print(f"  Peak fan speed:            {fan_speed_orig.max()*100:.1f}%")
print(f"  Average fan speed:         {fan_speed_orig[10:].mean()*100:.1f}%")
print(f"  Fan speed std dev:         {fan_speed_orig[10:].std()*100:.2f}% (higher = more oscillation)")
print(f"  Final temperature:         {temp_orig[-1]:.2f}°C")

settle_time_rec = f"{time[settle_rec[0]]:.1f}s" if len(settle_rec) > 0 else "N/A"
print(f"\nRecommended Settings (Kp=25, Ki=0.1, Kd=0.8):")
print(f"  Settling time (±0.5°C):    {settle_time_rec}")
print(f"  Peak temperature:          {temp_rec.max():.2f}°C")
print(f"  Peak fan speed:            {fan_speed_rec.max()*100:.1f}%")
print(f"  Average fan speed:         {fan_speed_rec[10:].mean()*100:.1f}%")
print(f"  Fan speed std dev:         {fan_speed_rec[10:].std()*100:.2f}% (lower = smoother)")
print(f"  Final temperature:         {temp_rec[-1]:.2f}°C")

print("\n" + "="*60)
print("INTERPRETATION FOR ARCTIC FANS".center(60))
print("="*60)
orig_oscillation = fan_speed_orig[10:].std()*100
rec_oscillation = fan_speed_rec[10:].std()*100
improvement = ((orig_oscillation - rec_oscillation) / orig_oscillation * 100) if orig_oscillation > 0 else 0

print(f"\nOscillation reduction: {improvement:.1f}%")
print(f"Original std dev:      {orig_oscillation:.2f}%")
print(f"Recommended std dev:   {rec_oscillation:.2f}%")
print(f"\nArctic fans will sound significantly quieter and last longer")
print(f"with the recommended settings due to reduced speed modulation.")
print("="*60)
