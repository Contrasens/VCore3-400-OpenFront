# Retraction overview — per filament

This file lists all retraction-related settings found in `PrusaSlicer_BOSS_config_bundle.ini` for each filament profile.

## Filament: Eryone TPU 95A HF@V-Core
- `filament_type`: TPU
- `filament_retract_length`: 0.7
- `filament_retract_speed`: nil
- `filament_deretract_speed`: nil
- `filament_retract_restart_extra`: nil
- `filament_retract_layer_change`: 1
- `filament_retract_before_travel`: nil
- `filament_retract_before_wipe`: nil
- `filament_retract_length_toolchange`: nil
- `filament_retract_restart_extra_toolchange`: nil
- `filament_retract_lift`: nil
- `filament_retract_lift_above`: nil
- `filament_retract_lift_below`: nil

## Filament: Maliang TPU HF@V-Core
- `filament_type`: TPU
- `filament_retract_length`: 0.7
- `filament_retract_speed`: nil
- `filament_deretract_speed`: nil
- `filament_retract_restart_extra`: nil
- `filament_retract_layer_change`: 1
- `filament_retract_before_travel`: nil
- `filament_retract_before_wipe`: nil
- `filament_retract_length_toolchange`: nil
- `filament_retract_restart_extra_toolchange`: nil
- `filament_retract_lift`: nil
- `filament_retract_lift_above`: nil
- `filament_retract_lift_below`: nil

## Filament: Sunlu PETG HF@V-Core
- `filament_type`: PETG
- `filament_retract_length`: 1.2
- `filament_retract_speed`: nil
- `filament_deretract_speed`: nil
- `filament_retract_restart_extra`: nil
- `filament_retract_layer_change`: 1
- `filament_retract_before_travel`: nil
- `filament_retract_before_wipe`: nil
- `filament_retract_length_toolchange`: nil
- `filament_retract_restart_extra_toolchange`: nil
- `filament_retract_lift`: nil
- `filament_retract_lift_above`: nil
- `filament_retract_lift_below`: nil

## Filament: Sunlu PETG HF@V-Core BLACK
- `filament_type`: PETG
- `filament_retract_length`: 1
- `filament_retract_speed`: 60
- `filament_deretract_speed`: 40
- `filament_retract_restart_extra`: 0.5
- `filament_retract_layer_change`: 1
- `filament_retract_before_travel`: nil
- `filament_retract_before_wipe`: nil
- `filament_retract_length_toolchange`: nil
- `filament_retract_restart_extra_toolchange`: nil
- `filament_retract_lift`: nil
- `filament_retract_lift_above`: nil
- `filament_retract_lift_below`: nil

---
Notes:
- `nil` means the setting is not explicitly set in the filament profile and PrusaSlicer/inherited profile defaults will apply.
- Global/print-profile retraction flags such as `only_retract_when_crossing_perimeters` live in the print profile sections and still affect behavior unless overridden by filament or printer settings.
