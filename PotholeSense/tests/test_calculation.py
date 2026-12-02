"""Offline unit checks for the documented estimation formulas."""
def estimate(length_cm, width_cm, depth_cm, density=2400, wastage_pct=10, price=15):
    volume_cm3 = length_cm * width_cm * depth_cm
    volume_m3 = volume_cm3 / 1_000_000
    material = volume_m3 * density
    wastage = material * wastage_pct / 100
    total = material + wastage
    return volume_cm3, volume_m3, material, wastage, total, total * price

def test_reference_example():
    values = estimate(12, 8, 2)
    assert values[0] == 192
    assert round(values[1], 6) == 0.000192
    assert round(values[2], 2) == 0.46
    assert round(values[4], 2) == 0.51
    assert round(values[5], 2) == 7.60

if __name__ == "__main__":
    test_reference_example()
    print("Calculation test passed.")
