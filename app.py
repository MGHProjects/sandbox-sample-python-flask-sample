"""
Unit Converter — Python Flask Web App
Supports: Length, Weight, Temperature, Speed, Data Storage
"""
from flask import Flask, request, jsonify

app = Flask(__name__)

CONVERSIONS = {
    "length": {
        "meter": 1, "kilometer": 1000, "centimeter": 0.01, "millimeter": 0.001,
        "mile": 1609.344, "yard": 0.9144, "foot": 0.3048, "inch": 0.0254,
    },
    "weight": {
        "kilogram": 1, "gram": 0.001, "milligram": 0.000001, "metric_ton": 1000,
        "pound": 0.453592, "ounce": 0.0283495, "stone": 6.35029,
    },
    "speed": {
        "m/s": 1, "km/h": 0.277778, "mph": 0.44704, "knot": 0.514444, "ft/s": 0.3048,
    },
    "data": {
        "byte": 1, "kilobyte": 1024, "megabyte": 1048576, "gigabyte": 1073741824,
        "terabyte": 1099511627776, "bit": 0.125,
    },
}


def convert_temperature(value, from_u, to_u):
    # Normalize to Celsius first
    if from_u == "celsius":
        c = value
    elif from_u == "fahrenheit":
        c = (value - 32) * 5 / 9
    elif from_u == "kelvin":
        c = value - 273.15
    else:
        return None
    # Convert from Celsius to target
    if to_u == "celsius":
        return round(c, 4)
    elif to_u == "fahrenheit":
        return round(c * 9 / 5 + 32, 4)
    elif to_u == "kelvin":
        return round(c + 273.15, 4)
    return None


def convert(category, value, from_unit, to_unit):
    if category == "temperature":
        return convert_temperature(value, from_unit, to_unit)
    units = CONVERSIONS.get(category)
    if not units or from_unit not in units or to_unit not in units:
        return None
    base = value * units[from_unit]
    return round(base / units[to_unit], 6)


@app.route("/api/convert", methods=["POST"])
def api_convert():
    data = request.get_json()
    result = convert(data["category"], float(data["value"]), data["from"], data["to"])
    if result is None:
        return jsonify({"error": "Invalid conversion"}), 400
    return jsonify({"result": result, "expression": f'{data["value"]} {data["from"]} = {result} {data["to"]}'})


@app.route("/api/units/<category>")
def api_units(category):
    if category == "temperature":
        return jsonify(["celsius", "fahrenheit", "kelvin"])
    units = CONVERSIONS.get(category)
    if not units:
        return jsonify({"error": "Unknown category"}), 404
    return jsonify(list(units.keys()))


@app.route("/")
def index():
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Unit Converter</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Segoe UI',sans-serif;background:#0c0a1a;color:#e0e0e0;min-height:100vh;display:flex;align-items:center;justify-content:center}
.card{background:linear-gradient(145deg,#1a1833,#12101f);border:1px solid #2a2745;border-radius:20px;padding:2.5rem;width:420px;box-shadow:0 20px 60px rgba(0,0,0,.5)}
h1{text-align:center;font-size:1.8rem;background:linear-gradient(135deg,#a78bfa,#ec4899);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:.3rem}
.sub{text-align:center;color:#6b6b8d;font-size:.85rem;margin-bottom:1.8rem}
label{font-size:.8rem;color:#8b8ba0;text-transform:uppercase;letter-spacing:1px;display:block;margin-bottom:.3rem;margin-top:1rem}
select,input{width:100%;background:#0e0c1a;border:1px solid #2a2745;color:#e0e0e0;padding:.7rem;border-radius:10px;font-size:1rem;outline:none;transition:border .2s}
select:focus,input:focus{border-color:#a78bfa}
.row{display:flex;gap:.5rem;align-items:flex-end}
.row>div{flex:1}
.swap{background:none;border:2px solid #2a2745;color:#a78bfa;width:40px;height:40px;border-radius:50%;cursor:pointer;font-size:1.2rem;display:flex;align-items:center;justify-content:center;transition:all .2s;flex-shrink:0;margin-bottom:2px}
.swap:hover{background:#a78bfa22;border-color:#a78bfa}
.result-box{margin-top:1.5rem;background:#a78bfa15;border:1px solid #a78bfa30;border-radius:12px;padding:1.2rem;text-align:center;min-height:60px;display:flex;align-items:center;justify-content:center;font-size:1.1rem;font-weight:600;color:#c4b5fd;transition:all .3s}
.cats{display:flex;gap:.3rem;flex-wrap:wrap;justify-content:center;margin-bottom:1rem}
.cat{background:#1a1833;border:1px solid #2a2745;color:#8b8ba0;padding:.35rem .7rem;border-radius:8px;cursor:pointer;font-size:.8rem;transition:all .2s}
.cat.active{border-color:#a78bfa;color:#a78bfa;background:#a78bfa15}
</style>
</head>
<body>
<div class="card">
<h1>🔄 Unit Converter</h1>
<p class="sub">Length · Weight · Temperature · Speed · Data</p>
<div class="cats" id="cats"></div>
<label>Value</label>
<input type="number" id="value" value="1" step="any">
<div class="row">
<div><label>From</label><select id="from"></select></div>
<button class="swap" onclick="swapUnits()" title="Swap units">⇄</button>
<div><label>To</label><select id="to"></select></div>
</div>
<div class="result-box" id="result">—</div>
</div>
<script>
const categories=["length","weight","temperature","speed","data"];
let cat="length";
function renderCats(){document.getElementById("cats").innerHTML=categories.map(c=>'<span class="cat'+(c===cat?' active':'')+'" onclick="setCat(\\''+c+'\\')">'+c[0].toUpperCase()+c.slice(1)+'</span>').join("")}
async function setCat(c){cat=c;renderCats();const r=await fetch("/api/units/"+c);const units=await r.json();const from=document.getElementById("from"),to=document.getElementById("to");from.innerHTML=units.map((u,i)=>'<option value="'+u+'"'+(i===0?" selected":"")+'>'+u.replace(/_/g," ")+'</option>').join("");to.innerHTML=units.map((u,i)=>'<option value="'+u+'"'+(i===1?" selected":"")+'>'+u.replace(/_/g," ")+'</option>').join("");doConvert()}
function swapUnits(){const f=document.getElementById("from"),t=document.getElementById("to");const tmp=f.value;f.value=t.value;t.value=tmp;doConvert()}
async function doConvert(){const v=document.getElementById("value").value;const f=document.getElementById("from").value;const t=document.getElementById("to").value;if(!v)return;const r=await fetch("/api/convert",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({category:cat,value:parseFloat(v),from:f,to:t})});const d=await r.json();document.getElementById("result").textContent=d.error||d.expression}
document.getElementById("value").addEventListener("input",doConvert);
document.getElementById("from").addEventListener("change",doConvert);
document.getElementById("to").addEventListener("change",doConvert);
renderCats();setCat("length");
</script>
</body>
</html>"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
