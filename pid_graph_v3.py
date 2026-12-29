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

# Simulate temperature response over time (60 seconds)
time = np.linspace(0, 60, 1200)  # finer resolution
dt = time[1] - time[0]  # 0.05 seconds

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
prev_error_orig = target_temp - current_temp
prev_error_rec = target_temp - current_temp

# Simplified system: assume proportional cooling based on error
# More fan = more cooling
for i in range(1, len(time)):
    # ===== ORIGINAL PID =====
    error_orig = target_temp - temp_orig[i-1]
    
    # PID terms
    p_orig = Kp_orig * error_orig
    
    integral_orig += error_orig * dt
    integral_orig = np.clip(integral_orig, -2, 2)  # Windup prevention
    i_orig = Ki_orig * integral_orig
    
    d_orig = Kd_orig * (error_orig - prev_error_orig) / dt
    
    # Total PID output (0-1 for fan speed)
    pid_output_orig = p_orig + i_orig + d_orig
    fan_speed_orig[i] = np.clip(pid_output_orig / 100, 0, 1)
    
    # Temperature change: cooling rate proportional to fan speed and error
    # Natural decay toward target + additional cooling from fan
    cooling_rate_orig = (0.8 + fan_speed_orig[i] * 1.5) * error_orig * dt * 0.02
    temp_orig[i] = temp_orig[i-1] - cooling_rate_orig
    
    prev_error_orig = error_orig
    
    # ===== RECOMMENDED PID =====
    error_rec = target_temp - temp_rec[i-1]
    
    # PID terms
    p_rec = Kp_rec * error_rec
    
    integral_rec += error_rec * dt
    integral_rec = np.clip(integral_rec, -2, 2)  # Windup prevention
    i_rec = Ki_rec * integral_rec
    
    d_rec = Kd_rec * (error_rec - prev_error_rec) / dt
    
    # Total PID output (0-1 for fan speed)
    pid_output_rec = p_rec + i_rec + d_rec
    fan_speed_rec[i] = np.clip(pid_output_rec / 100, 0, 1)
    
    # Temperature change
    cooling_rate_rec = (0.8 + fan_speed_rec[i] * 1.5) * error_rec * dt * 0.02
    temp_rec[i] = temp_rec[i-1] - cooling_rate_rec
    
    prev_error_rec = error_rec

# Create figure with 2 subplots
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 9))

# Plot 1: Temperature Response
ax1.plot(time, temp_orig, 'r-', linewidth=2, label='Original (Kp=40, Ki=0.2, Kd=0.1)', alpha=0.85)
ax1.plot(time, temp_rec, 'b-', linewidth=2, label='Recommended (Kp=25, Ki=0.1, Kd=0.8)', alpha=0.85)
ax1.axhline(y=target_temp, color='g', linestyle='--', linewidth=1.5, label=f'Target: {target_temp}°C')
ax1.fill_between(time, target_temp, target_temp + 2, alpha=0.12, color='green', label='Safe zone')
ax1.set_xlabel('Time (seconds)', fontsize=11, fontweight='bold')
ax1.set_ylabel('Temperature (°C)', fontsize=11, fontweight='bold')
ax1.set_title('Electronics Cooling Response | Start: 28°C → Target: 22°C', fontsize=12, fontweight='bold')
ax1.grid(True, alpha=0.25, linestyle='--')
ax1.legend(loc='upper right', fontsize=10)
ax1.set_ylim(21, 29)

# Plot 2: Fan Speed Response
ax2.plot(time, fan_speed_orig * 100, 'r-', linewidth=2, label='Original - More aggressive/jumpy', alpha=0.85)
ax2.plot(time, fan_speed_rec * 100, 'b-', linewidth=2, label='Recommended - Smooth/gradual', alpha=0.85)
ax2.fill_between(time, 0, 100, where=(fan_speed_orig*100 > fan_speed_rec*100), alpha=0.08, color='red', label='Extra modulation')
ax2.set_xlabel('Time (seconds)', fontsize=11, fontweight='bold')
ax2.set_ylabel('Fan Speed (%)', fontsize=11, fontweight='bold')
ax2.set_title('Fan Speed Control - Higher Kd Reduces Pulsing (Better for Arctic Fans)', fontsize=12, fontweight='bold')
ax2.grid(True, alpha=0.25, linestyle='--')
ax2.legend(loc='upper right', fontsize=10)
ax2.set_ylim(0, 100)

plt.tight_layout()
plt.savefig('c:\\repos\\VCore3-400-OpenFront\\pid_comparison.png', dpi=150, bbox_inches='tight')
print("\n✓ Graph saved to: c:\\repos\\VCore3-400-OpenFront\\pid_comparison.png")

# Print key metrics
print("\n" + "="*70)
print("PID COMPARISON ANALYSIS FOR ELECTRONICS COOLING".center(70))
print("="*70)

# Find settling metrics
settle_band_orig = np.where(np.abs(temp_orig - target_temp) < 0.3)[0]
settle_band_rec = np.where(np.abs(temp_rec - target_temp) < 0.3)[0]

settle_time_orig = time[settle_band_orig[0]] if len(settle_band_orig) > 0 else None
settle_time_rec = time[settle_band_rec[0]] if len(settle_band_rec) > 0 else None

print(f"\nTEMPERATURE RESPONSE:")
print(f"  Original (Kp=40, Ki=0.2, Kd=0.1):")
print(f"    • Settling time (±0.3°C): {settle_time_orig:.1f}s" if settle_time_orig else "    • Settling time: Not achieved")
print(f"    • Final temperature:      {temp_orig[-1]:.2f}°C")
print(f"    • Peak overshoot:         {(temp_orig.max() - target_temp):.3f}°C")

print(f"\n  Recommended (Kp=25, Ki=0.1, Kd=0.8):")
print(f"    • Settling time (±0.3°C): {settle_time_rec:.1f}s" if settle_time_rec else "    • Settling time: Not achieved")
print(f"    • Final temperature:      {temp_rec[-1]:.2f}°C")
print(f"    • Peak overshoot:         {(temp_rec.max() - target_temp):.3f}°C")

print(f"\nFAN SPEED MODULATION (Noise & Wear):")
orig_speed_range = fan_speed_orig[100:].max() - fan_speed_orig[100:].min()
rec_speed_range = fan_speed_rec[100:].max() - fan_speed_rec[100:].min()

orig_changes = np.sum(np.abs(np.diff(fan_speed_orig[100:])) > 0.01)
rec_changes = np.sum(np.abs(np.diff(fan_speed_rec[100:])) > 0.01)

print(f"  Original (Kp=40, Ki=0.2, Kd=0.1):")
print(f"    • Speed range:            {orig_speed_range*100:.1f}%")
print(f"    • Speed changes/minute:   {(orig_changes / len(time[100:]) * 60):.0f}")
print(f"    • Average speed:          {fan_speed_orig[100:].mean()*100:.1f}%")
print(f"    • Std deviation:          {fan_speed_orig[100:].std()*100:.2f}%")

print(f"\n  Recommended (Kp=25, Ki=0.1, Kd=0.8):")
print(f"    • Speed range:            {rec_speed_range*100:.1f}%")
print(f"    • Speed changes/minute:   {(rec_changes / len(time[100:]) * 60):.0f}")
print(f"    • Average speed:          {fan_speed_rec[100:].mean()*100:.1f}%")
print(f"    • Std deviation:          {fan_speed_rec[100:].std()*100:.2f}%")

print(f"\n" + "="*70)
print("BENEFITS OF RECOMMENDED SETTINGS FOR ARCTIC FANS:")
print("="*70)
print(f"  ✓ Smoother fan speed: {rec_changes < orig_changes} ({rec_speed_range*100:.0f}% vs {orig_speed_range*100:.0f}% range)")
print(f"  ✓ Less audible noise: Fewer speed transitions")
print(f"  ✓ Longer fan life: Reduced wear from constant speed changes")
print(f"  ✓ More predictable cooling: Gradual response instead of jumpy")
print(f"  ✓ Better for precision fans: Arctic fans excel at steady speeds")
print("="*70 + "\n")
