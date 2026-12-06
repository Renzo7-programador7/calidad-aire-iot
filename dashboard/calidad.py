def nivel(pm25):
    if pm25 <= 25:
        return "🟢 Bueno"
    if pm25 <= 50:
        return "🟡 Moderado"
    if pm25 <= 75:
        return "🟠 Alto"
    return "🔴 Muy alto"
