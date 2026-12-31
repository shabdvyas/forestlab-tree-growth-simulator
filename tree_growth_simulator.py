"""ForestLab Tree Growth Simulator - logistic growth with environment modifiers."""
import math
from dataclasses import dataclass

@dataclass
class Species:
    name: str
    max_height_m: float
    max_dbh_cm: float
    growth_rate: float
    wood_density: float  # g/cm3

SPECIES = {
    "teak": Species("Teak", 35, 80, 0.18, 0.65),
    "sal": Species("Sal", 40, 90, 0.14, 0.72),
    "pine": Species("Pine", 45, 70, 0.22, 0.50),
    "oak": Species("Oak", 30, 100, 0.11, 0.68),
}

def env_factor(rainfall_mm, sunlight_hours, soil_quality):
    rain = min(rainfall_mm / 1200, 1.25)
    sun = min(sunlight_hours / 8, 1.2)
    soil = 0.5 + soil_quality  # soil_quality 0..1
    return max(0.3, min(1.4, (rain + sun + soil) / 3))

def logistic(maximum, rate, age, midpoint=18):
    return maximum / (1 + math.exp(-rate * (age - midpoint)))

def biomass_kg(height_m, dbh_cm, density):
    # Simplified allometric equation: volume of tapered cylinder * density
    radius_m = (dbh_cm / 100) / 2
    volume = math.pi * radius_m ** 2 * height_m * 0.42
    return volume * density * 1000

def simulate(species_key, years, rainfall_mm=1100, sunlight_hours=7.5, soil_quality=0.7):
    sp = SPECIES[species_key]
    factor = env_factor(rainfall_mm, sunlight_hours, soil_quality)
    rows = []
    for age in range(1, years + 1):
        eff_age = age * factor
        h = logistic(sp.max_height_m, sp.growth_rate * 1.6, eff_age, 16)
        dbh = logistic(sp.max_dbh_cm, sp.growth_rate * 1.3, eff_age, 22)
        rows.append((age, round(h, 2), round(dbh, 2), round(biomass_kg(h, dbh, sp.wood_density), 1)))
    return sp, factor, rows

def annual_increment(rows):
    return [(rows[i][0], round(rows[i][1] - rows[i-1][1], 2)) for i in range(1, len(rows))]

def main():
    for key in SPECIES:
        sp, factor, rows = simulate(key, 30)
        print(f"\n{sp.name}: env factor={factor:.2f}, max height={sp.max_height_m}m")
        print(" Age | Height(m) | DBH(cm) | Biomass(kg)")
        for age, h, dbh, bio in rows[::5]:
            print(f" {age:3d} | {h:9.2f} | {dbh:7.2f} | {bio:10.1f}")
        inc = annual_increment(rows)
        peak = max(inc, key=lambda x: x[1])
        print(f" Peak height growth: {peak[1]} m/yr at age {peak[0]}")
        print(f" CO2 stored approx: {rows[-1][3] * 0.47 * 3.67:.1f} kg")
    dry = simulate("teak", 20, rainfall_mm=500, sunlight_hours=9, soil_quality=0.3)[2]
    wet = simulate("teak", 20, rainfall_mm=1500, sunlight_hours=7, soil_quality=0.9)[2]
    print(f"\nTeak at 20y dry site: {dry[-1][1]}m vs wet site: {wet[-1][1]}m")

if __name__ == "__main__":
    main()
