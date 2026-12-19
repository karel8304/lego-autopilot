# LEGO AUTOPILOT 6.0 – iPhone přímo s SPIKE Hubem (bez Macu)

**iPhone (Bluefy) → Bluetooth → SPIKE Prime Hub (Pybricks)**
Appka je teď webová stránka `index.html`. Safari ani Scriptable Bluetooth neumí, Bluefy ano.

## Jednou
1. **Firmware Pybricks do hubu:** na Macu v Chrome otevři https://code.pybricks.com → ⚙ → *Install Pybricks firmware* → SPIKE Prime → podle průvodce (USB kabel). Zpět na LEGO firmware jde kdykoli v aplikaci LEGO SPIKE.
2. **Na iPhone nainstaluj Bluefy** (App Store, zdarma).
3. **Stránka na webu:** `index.html` musí být na https adrese (Bluefy ji otevře a přidáš si ji na plochu).

## Každá jízda
1. Zapni hub.
2. V Bluefy otevři stránku → 🎮 Jízda → **🔵 Připojit hub** → vyber hub.
3. Program pro auto se do hubu nahraje sám (pár sekund). Pak ▲ ▼ ◀ ▶ STOP.
4. Když spojení spadne, auto do 1,5 s samo zastaví.

## Úpravy
- Porty motorů a směry: začátek `hub_autopilot.py` (A levý, B pravý). Po změně ho musí Claude znovu zabudovat do `index.html`.
- Zatáčí obráceně: v `index.html` nastav `SWAP_LR=true`.
- Mapa se ukládá v prohlížeči (Bluefy), ne ve Scriptable – starou mapu je potřeba nakreslit znovu.
