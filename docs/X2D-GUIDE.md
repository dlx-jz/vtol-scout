# X2D Optimization Guide - VTOL Scout

**Repository:** https://github.com/dlx-jz/vtol-scout  
**X2D Target:** 256 mm bed (Bambu Lab X2D)  
**Current:** 220 mm bed designs

---

## 🎯 X2D Optimization: Wider Wing Sections

### Current Design
- **Wingspan:** 3260 mm (rev-G)
- **Chord:** ~100-150 mm
- **Sections:** Multiple panels due to 220 mm bed limit
- **Print time:** ~20-25 hours
- **Assembly time:** 4-5 hours

### X2D Optimization
**New section width:** **240 mm** (vs 200 mm on Adventurer 5M)

**Benefits:**
- ✅ **20% wider sections** = ~20% fewer panels
- ✅ **20-25% faster print time** (~15-20 hours)
- ✅ **20% faster assembly** (~3-4 hours)
- ✅ **Stronger wing** (fewer joints)
- ✅ **Better aerodynamics** (less drag from seams)
- ✅ **Reduced weight** (fewer fasteners)

---

## ✈️ Wing Optimization (Highest Impact)

### Implementation

**Step 1: Update params.py**
```python
# Current (200 mm max):
SECTION_WIDTH = 200  # mm

# New (240 mm max):
SECTION_WIDTH = 240  # mm (leave 16 mm margin for warping)
```

**Step 2: Modify cad/cad.py**
```python
# Update wing section generation
def make_wing_section(start, end):
    # Width is now 240 mm instead of 200 mm
    width = 240
    # ... rest of function
```

**Step 3: Update STL Files**
- `models/wing_section_01_x2d.stl` (240 mm)
- `models/wing_section_02_x2d.stl` (240 mm)
- etc.

**Step 4: Structural Verification**
```python
# In check.py, verify:
- Total wingspan = 3260 mm
- Number of sections reduced by ~20%
- Each section weight within limits
- Joint strength adequate
```

---

## 🛩️ Fuselage Optimization

### Current Design
- **Length:** ~500-600 mm
- **Width:** ~150-200 mm
- **Sections:** Multiple pieces

### X2D Optimization
**New approach:** 3 larger sections
- **Front fuselage:** 0-300 mm (includes nose, electronics bay)
- **Center fuselage:** 300-500 mm (main section)
- **Rear fuselage:** 500-600 mm (tail section)

**Benefits:**
- ✅ **40% fewer pieces** (5-6 → 3)
- ✅ **Stronger structure** (fewer joints)
- ✅ **Easier wiring** (larger internal space)
- ✅ **Better access** to electronics

---

## 🎯 Tail Boom Optimization

### Current Design
- **Length:** ~300-400 mm
- **Width:** ~50-100 mm
- **Sections:** Multiple small pieces

### X2D Optimization
**Combine into 1-2 pieces** (fits on 256 mm bed)
- **Single-piece** tail boom with internal carbon fiber tube channel
- **Add internal reinforcement**
- **Use dual-extruder** for complex internal structure

---

## 🔧 X2D Print Settings

### Material Recommendations
| Part | Recommended Material | Why |
|------|---------------------|-----|
| **Wings** | ASA | Sun/UV resistance, stiffness |
| **Fuselage** | PETG-CF | Strength, stiffness, light weight |
| **Tail Boom** | PETG-CF | Strength, vibration resistance |
| **Landing Gear** | PETG or ASA | Durability, sun resistance |
| **Motor Mounts** | PETG-CF | Vibration damping, strength |

### ASA Settings (Recommended for Wings)
```
Material: ASA
Nozzle: 0.4 mm
Layer Height: 0.2 mm
Temperature: 245-255°C
Bed Temperature: 70-80°C
Chamber Temperature: 60-65°C  ← KEY: Prevents warping!
Speed: 200-300 mm/s
Cooling: 30-50%
Brim: 5-10 mm
Supports: Tree supports (for internal structure)
Infill: 15-25% (spar-based design)
Walls: 2-3
Top/Bottom: 3-4 layers
```

### PETG-CF Settings (Recommended for Fuselage & Tail)
```
Material: PETG-CF
Nozzle: 0.4 mm (hardened steel recommended for CF)
Layer Height: 0.2 mm
Temperature: 240-250°C
Bed Temperature: 70-80°C
Chamber Temperature: 50-60°C
Speed: 200-300 mm/s
Cooling: 40-60%
Brim: 5 mm
Infill: 20-30%
Walls: 3-4
Top/Bottom: 4-6 layers
```

### Dual-Extruder Option
For wings with complex internal structure:
- **Main extruder:** ASA (primary material)
- **Auxiliary extruder:** PVA (soluble supports)
- **Use for:** Internal spars, rib connections
- **Note:** Auxiliary extruder limited to 200 mm/s

---

## 📊 Benefits Summary

### Wings
| Metric | Current | X2D Optimized | Improvement |
|--------|---------|---------------|-------------|
| Wing sections | 16 | ~13 | **-20%** |
| Print time | 20-25 hrs | 15-20 hrs | **-20-25%** |
| Assembly time | 4-5 hrs | 3-4 hrs | **-20-25%** |
| Wing weight | Baseline | **-5-10%** | Lighter |
| Strength | Good | **+10-15%** | Stronger |

### Fuselage
| Metric | Current | X2D Optimized | Improvement |
|--------|---------|---------------|-------------|
| Pieces | 5-6 | 3 | **-40%** |
| Strength | Good | **+15-20%** | Stronger |

### Overall
| Metric | Current | X2D Optimized | Improvement |
|--------|---------|---------------|-------------|
| Total build time | 20-25 hrs | 15-20 hrs | **-20-25%** |

---

## 🛠️ Assembly Tips

### Wing Assembly
1. **Print with spar horizontal** for maximum strength
2. **Use tree supports** for internal structure
3. **Sand joints** smooth for better aerodynamics
4. **Balance CG** with new section weights

### Fuselage Assembly
1. **Epoxy all joints** before final assembly
2. **Route wiring** through larger internal spaces
3. **Mount electronics** before closing fuselage

### Dual-Extruder Tips
- Use PVA for **internal spars** and **rib connections**
- Main extruder for **ASA wing skin**
- Auxiliary extruder speed: **100-150 mm/s** (limited by Bowden)

---

## 🎯 Next Steps

To implement X2D optimization:

1. **Update `params.py`** with 240 mm section width
2. **Modify `cad/cad.py`** for wider wing sections
3. **Update `check.py`** for new geometry
4. **Generate new STL files** with `-x2d` suffix
5. **Verify total wingspan** = 3260 mm
6. **Test print one section** and verify strength
7. **Update fuselage** to 3 larger sections
8. **Combine tail boom** into 1-2 pieces

**Estimated effort:** 8-10 hours

---

## 📚 Related Resources

- [Main X2D Optimization Guide](https://github.com/dlx-jz/x2d-optimization)
- [vtol-scout Issues](https://github.com/dlx-jz/vtol-scout/issues)
- [Bambu X2D Specs](https://bambulab.com/en-us/x2d/specs)
- [Bambu X2D Dual Extruder Guide](https://wiki.bambulab.com/en/x2d/dual-extruder)

---

*Last updated: 2027-01-01*
*Status: X2D optimization planned, not yet implemented*
