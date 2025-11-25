# Rotating Machine Fault Knowledge Base

## Normal Operation
When a rotating machine is operating normally:
- Vibration levels are low and consistent across all axes (X, Y, Z)
- FFT spectrum shows dominant frequency at 1X (running speed) with minimal harmonics
- No unusual peaks or sidebands in the frequency spectrum
- Temperature remains stable within operating range
- No unusual sounds or vibrations

### Maintenance Recommendations for Normal Operation:
- Continue regular monitoring schedule
- Perform routine lubrication as per schedule
- Check alignment during next scheduled maintenance
- Document baseline vibration levels for future comparison
- Maintain cleanliness of machine and surrounding area

---

## Bearing Fault
Bearing faults are one of the most common failures in rotating machinery.

### Causes of Bearing Faults:
- Inadequate or contaminated lubrication
- Misalignment causing uneven load distribution
- Improper installation or mounting
- Fatigue from prolonged operation
- Contamination from dirt, moisture, or debris
- Electrical discharge damage (in motors)
- Excessive loads beyond bearing capacity

### Symptoms of Bearing Faults:
- High-frequency vibration components (typically 500Hz-20kHz)
- Bearing characteristic frequencies (BPFO, BPFI, BSF, FTF)
- Increased noise levels (grinding, squealing, or rumbling)
- Elevated temperature at bearing housing
- Metal particles in lubricant
- Irregular vibration patterns

### FFT Characteristics:
- Peaks at bearing defect frequencies
- Harmonics and sidebands around bearing frequencies
- Elevated noise floor in high-frequency range
- Modulation patterns indicating rolling element defects

### Recommended Actions for Bearing Fault:
1. **Immediate Actions:**
   - Reduce load if possible
   - Check and replenish lubrication
   - Monitor temperature closely
   - Plan for bearing replacement

2. **Short-term Actions:**
   - Order replacement bearings
   - Schedule maintenance window
   - Prepare necessary tools and equipment
   - Inspect shaft and housing for damage

3. **During Replacement:**
   - Use proper bearing handling techniques
   - Ensure correct bearing type and specifications
   - Check shaft and housing dimensions
   - Apply correct preload and clearance
   - Use appropriate lubrication quantity and type

4. **Root Cause Analysis:**
   - Examine failed bearing for failure mode
   - Check alignment and mounting
   - Verify lubrication system function
   - Review operating conditions

---

## Unbalance Fault
Mass unbalance occurs when the center of mass doesn't coincide with the center of rotation.

### Causes of Unbalance:
- Manufacturing tolerances and defects
- Uneven material buildup (fouling, deposits)
- Material loss (erosion, corrosion, breakage)
- Loose or missing balance weights
- Thermal distortion during operation
- Assembly errors
- Bent shaft

### Symptoms of Unbalance:
- Dominant vibration at 1X running speed
- Vibration increases with speed (proportional to speed squared)
- Radial vibration typically greater than axial
- Smooth, sinusoidal vibration waveform
- Phase remains relatively stable

### FFT Characteristics:
- Strong peak at 1X (fundamental running speed)
- Minimal harmonics compared to 1X amplitude
- Clean spectrum with dominant 1X peak
- Phase difference between horizontal and vertical typically 90°

### Recommended Actions for Unbalance:
1. **Immediate Actions:**
   - Reduce operating speed if vibration is severe
   - Check for visible damage or missing parts
   - Inspect for material buildup

2. **Diagnostic Steps:**
   - Perform single-plane or two-plane balancing
   - Use trial weight method or influence coefficient method
   - Measure vibration at multiple speeds
   - Check for bent shaft (1X at slow roll)

3. **Corrective Actions:**
   - Add or remove balance weights
   - Clean rotor if deposits present
   - Replace damaged components
   - Re-machine if necessary

4. **Balancing Procedure:**
   - Identify correction planes
   - Measure initial vibration and phase
   - Add trial weights and measure response
   - Calculate correction weights and angles
   - Apply final correction and verify

---

## Misalignment Fault
Misalignment occurs when shafts or couplings are not properly aligned.

### Types of Misalignment:
1. **Angular Misalignment:** Shaft centerlines intersect at an angle
2. **Parallel (Offset) Misalignment:** Shaft centerlines are parallel but offset
3. **Combined Misalignment:** Both angular and parallel components present

### Causes of Misalignment:
- Improper installation or setup
- Thermal growth during operation
- Foundation settling or movement
- Soft foot condition
- Pipe strain on equipment
- Coupling wear or damage
- Previous maintenance errors

### Symptoms of Misalignment:
- Strong 2X vibration component (twice running speed)
- High axial vibration levels
- Coupling wear and heating
- Seal failures and leakage
- Bearing failures (often on both driver and driven)
- Flexible coupling element deterioration

### FFT Characteristics:
- Elevated 1X and 2X components
- 2X often dominant or comparable to 1X
- High axial vibration relative to radial
- Harmonics (3X, 4X) may be present
- Phase relationship between machines indicates misalignment type

### Recommended Actions for Misalignment:
1. **Immediate Actions:**
   - Check coupling condition
   - Verify soft foot condition
   - Measure current alignment

2. **Alignment Procedure:**
   - Perform laser or dial indicator alignment
   - Check and correct soft foot first
   - Account for thermal growth
   - Verify pipe strain is relieved
   - Document alignment readings

3. **Tolerances:**
   - Follow coupling manufacturer specifications
   - Consider operating speed requirements
   - Tighter tolerances for higher speeds

4. **Verification:**
   - Measure vibration after alignment
   - Monitor for improvement
   - Recheck alignment after thermal stabilization

---

## General Maintenance Best Practices

### Vibration Monitoring:
- Establish baseline measurements for healthy condition
- Regular trending to detect changes early
- Use consistent measurement points and techniques
- Document all measurements and observations

### Lubrication:
- Follow manufacturer recommendations
- Use correct lubricant type and quantity
- Monitor lubricant condition
- Implement contamination control

### Documentation:
- Maintain complete maintenance history
- Record all vibration data
- Document repairs and replacements
- Track failure patterns

### Training:
- Ensure personnel are properly trained
- Stay updated on latest techniques
- Share knowledge across team
- Learn from failures

---

## Severity Assessment Guidelines

### Vibration Severity Levels (ISO 10816):
- **Good:** Machine can operate indefinitely
- **Satisfactory:** Suitable for long-term operation
- **Unsatisfactory:** May cause damage, remedial action needed
- **Unacceptable:** Damage will occur, immediate action required

### Priority Guidelines:
- **Normal:** Continue regular monitoring
- **Warning:** Increase monitoring frequency, plan maintenance
- **Alert:** Schedule maintenance soon, prepare parts
- **Danger:** Stop machine, immediate repair required
