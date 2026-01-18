# ==========================================
# STREAMLIT TO-DO LIST APP (MULTI-LIST)
# ==========================================
#
# FEATURES:
# - Multiple lists management
# - Item attributes: Quantity, Category, Priority, Note, Due Date
# - Filtering & Sorting
# - Local persistence (data.json)
# - Gamification (XP & Levels)
# - Analytics Dashboard
# ==========================================

import streamlit as st
import json
import os
import uuid
from datetime import datetime, date, timedelta

# --- CONFIGURATION & CONSTANTS ---
DATA_FILE = "data.json"

CATEGORIES = [
    "Fruits/Légumes",
    "Viande/Poisson",
    "Épicerie",
    "Produits laitiers",
    "Hygiène",
    "Boissons",
    "Autre"
]

PRIORITIES = ["Basse", "Moyenne", "Haute"]
PRIORITY_MAP = {"Basse": 1, "Moyenne": 2, "Haute": 3}
PRIORITY_COLORS = {"Haute": "🔴", "Moyenne": "🟠", "Basse": "🟢"}

# --- DATA PERSISTENCE ---

def load_data():
    """Load data from JSON file or return default structure."""
    default_data = {
        "user_xp": 0,
        "user_level": 1,
        "lists": [
            {
                "id": str(uuid.uuid4()),
                "name": "Courses",
                "created_at": datetime.now().isoformat(),
                "items": []
            }
        ],
        "active_list_id": None
    }
    
    if not os.path.exists(DATA_FILE):
        return default_data

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Migration/Validation: Ensure user_xp exists
            if "user_xp" not in data:
                data["user_xp"] = 0
                data["user_level"] = 1
            if "lists" not in data:
                return default_data
            
            # Migration: Ensure history exists in lists
            for lst in data["lists"]:
                if "history" not in lst:
                    lst["history"] = {}
            
            # Migration: Ensure last_opened_date exists
            if "last_opened_date" not in data:
                data["last_opened_date"] = date.today().isoformat()
                
            return data
    except (json.JSONDecodeError, IOError):
        return default_data

def save_data():
    """Save current session state data to JSON file."""
    if "data" in st.session_state:
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(st.session_state["data"], f, indent=4, ensure_ascii=False)
        except IOError as e:
            st.error(f"Erreur de sauvegarde: {e}")

# --- DAILY ROLLOVER ---

def check_daily_rollover():
    """Checks if the day has changed and archives completed items."""
    data = st.session_state["data"]
    last_date_str = data.get("last_opened_date")
    if not last_date_str:
        data["last_opened_date"] = date.today().isoformat()
        save_data()
        return

    last_date = date.fromisoformat(last_date_str)
    today = date.today()

    if today > last_date:
        # Day changed! Archive ALL items.
        archived_count = 0
        rollover_date_str = last_date_str # Archive under the "last seen" date
        
        for lst in data["lists"]:
            if "history" not in lst:
                lst["history"] = {}
                
            # Archive EVERYTHING
            items_to_archive = lst["items"]
            
            if items_to_archive:
                # Add to history
                if rollover_date_str not in lst["history"]:
                    lst["history"][rollover_date_str] = []
                lst["history"][rollover_date_str].extend(items_to_archive)
                
                # Clear active list
                lst["items"] = []
                archived_count += len(items_to_archive)
        
        # Update last_opened_date
        data["last_opened_date"] = today.isoformat()
        save_data()
        
        if archived_count > 0:
            st.toast(f"🗓️ Nouveau jour ! {archived_count} tâches archivées (Tout nettoyé).")

# --- STATE MANAGEMENT FUNCTIONS ---

def get_active_list():
    active_id = st.session_state["data"].get("active_list_id")
    for lst in st.session_state["data"]["lists"]:
        if lst["id"] == active_id:
            return lst
    if st.session_state["data"]["lists"]:
        new_active = st.session_state["data"]["lists"][0]
        st.session_state["data"]["active_list_id"] = new_active["id"]
        save_data()
        return new_active
    return None

def create_list(name):
    new_list = {
        "id": str(uuid.uuid4()),
        "name": name,
        "created_at": datetime.now().isoformat(),
        "items": []
    }
    st.session_state["data"]["lists"].append(new_list)
    st.session_state["data"]["active_list_id"] = new_list["id"]
    save_data()
    st.success(f"Liste '{name}' créée !")

def rename_list(list_id, new_name):
    for lst in st.session_state["data"]["lists"]:
        if lst["id"] == list_id:
            lst["name"] = new_name
            save_data()
            st.success("Liste renommée !")
            return

def delete_list(list_id):
    st.session_state["data"]["lists"] = [l for l in st.session_state["data"]["lists"] if l["id"] != list_id]
    if st.session_state["data"]["active_list_id"] == list_id:
        st.session_state["data"]["active_list_id"] = None
    save_data()
    st.toast("Liste supprimée.")

def add_item(item_data):
    active_list = get_active_list()
    if active_list:
        active_list["items"].append(item_data)
        save_data()
        st.toast(f"Item '{item_data['name']}' ajouté !")

def update_item_status(item_id, done):
    active_list = get_active_list()
    if active_list:
        for item in active_list["items"]:
            if item["id"] == item_id:
                item["done"] = done
                save_data()
                break

def update_item_details(item_id, updated_fields):
    active_list = get_active_list()
    if active_list:
        for item in active_list["items"]:
            if item["id"] == item_id:
                item.update(updated_fields)
                save_data()
                st.toast("Item modifié !")
                break

def delete_item(item_id):
    active_list = get_active_list()
    if active_list:
        active_list["items"] = [i for i in active_list["items"] if i["id"] != item_id]
        save_data()
        st.toast("Item supprimé.")

# --- ANALYTICS ---

def render_analytics(items):
    st.subheader("📊 Tableau de Bord")
    
    if not items:
        st.info("Pas assez de données pour les statistiques.")
        return

    # Metrics Row
    total = len(items)
    done = len([i for i in items if i["done"]])
    todo = total - done
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Total", total)
    m2.metric("À faire", todo, delta=f"{todo} restant(s)", delta_color="off")
    m3.metric("Terminées", done, delta=f"{int(done/total*100) if total else 0}%", delta_color="normal")
    
    st.divider()
    
    st.subheader("Répartition par Catégorie")
    cat_counts = {}
    for i in items:
        cat = i.get("category", "Autre")
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
    
    st.bar_chart(cat_counts)

# --- INITIALIZATION ---

st.set_page_config(page_title="To-Do App Pro", page_icon="✅", layout="wide")

if "data" not in st.session_state:
    st.session_state["data"] = load_data()
    # Check for daily rollover immediately after loading
    check_daily_rollover()
    
    if not st.session_state["data"]["active_list_id"] and st.session_state["data"]["lists"]:
        st.session_state["data"]["active_list_id"] = st.session_state["data"]["lists"][0]["id"]

# --- SIDEBAR ---

with st.sidebar:
    st.title("🗂️ Listes")
    lists = st.session_state["data"]["lists"]
    
    if lists:
        list_options = {l["id"]: l["name"] for l in lists}
        selected_id = st.selectbox(
            "Liste active", 
            options=list_options.keys(), 
            format_func=lambda x: list_options[x],
            index=next((i for i, l in enumerate(lists) if l["id"] == st.session_state["data"].get("active_list_id")), 0)
        )
        if selected_id != st.session_state["data"].get("active_list_id"):
             st.session_state["data"]["active_list_id"] = selected_id
             st.rerun()

    with st.expander("➕ / ⚙️ Gestion Listes"):
        new_list_name = st.text_input("Nouvelle liste")
        if st.button("Créer"):
            if new_list_name.strip():
                create_list(new_list_name.strip())
                st.rerun()
        
        active_list = get_active_list()
        if active_list:
            st.divider()
            rename_val = st.text_input("Renommer", value=active_list["name"])
            if st.button("Renommer"):
                if rename_val.strip():
                    rename_list(active_list["id"], rename_val.strip())
                    st.rerun()

            # Duplicate List Feature
            if st.button("📋 Dupliquer liste"):
                new_list = {
                    "id": str(uuid.uuid4()),
                    "name": f"{active_list['name']} (Copie)",
                    "created_at": datetime.now().isoformat(),
                    # Deep copy of items with new IDs
                    "items": [
                        {**item, "id": str(uuid.uuid4())} for item in active_list["items"]
                    ]
                }
                st.session_state["data"]["lists"].append(new_list)
                st.session_state["data"]["active_list_id"] = new_list["id"]
                save_data()
                st.success("Liste dupliquée !")
                st.rerun()

            if st.button("🗑️ Supprimer liste", type="primary"):
                delete_list(active_list["id"])
                st.rerun()

    st.divider()
    with st.expander("💾 Backup / Debug"):
        st.download_button("Download JSON", data=json.dumps(st.session_state["data"], indent=4), file_name="todo_backup.json")
        
        if st.button("⏩ Simuler Lendemain", help="Force le changement de date pour tester l'archivage"):
             # Set last_opened_date to yesterday to simulate a natural progression
             yesterday = date.today() - timedelta(days=1)
             st.session_state["data"]["last_opened_date"] = yesterday.isoformat()
             save_data()
             st.rerun()

# --- MAIN AREA ---

if not active_list:
    st.info("👋 Bienvenue ! Veuillez créer une liste dans la barre latérale pour commencer.")
    st.stop()

# Header
st.title(f"{active_list['name']}")

# Tabs: List vs Analytics vs Calendar
tab_list, tab_analytics, tab_calendar = st.tabs(["📝 Tâches", "📊 Statistiques", "📅 Historique"])

with tab_list:
    # 1. ADD ITEM (Collapsible)
    with st.expander("➕ Ajouter une nouvelle tâche", expanded=False):
        with st.form("add_item"):
            c1, c2, c3 = st.columns([3, 1, 1])
            with c1: f_name = st.text_input("Nom de la tâche")
            with c2: f_cat = st.selectbox("Catégorie", CATEGORIES)
            with c3: f_prio = st.selectbox("Priorité", PRIORITIES, index=1)
            
            c4, c5 = st.columns([1, 4])
            with c4: f_qty = st.number_input("Qté", 1, value=1)
            with c5: f_note = st.text_input("Note / Détail (optionnel)")
            
            f_due = st.date_input("Échéance", value=None)
            
            if st.form_submit_button("Ajouter", type="primary"):
                if f_name.strip():
                    new_item = {
                        "id": str(uuid.uuid4()),
                        "name": f_name.strip(),
                        "qty": f_qty,
                        "category": f_cat,
                        "priority": f_prio,
                        "note": f_note.strip(),
                        "done": False,
                        "due_date": f_due.isoformat() if f_due else None,
                        "created_at": datetime.now().isoformat()
                    }
                    add_item(new_item)
                    st.rerun()
                else:
                    st.error("Nom requis.")

    # 2. FILTERS & OPTIONS
    with st.container():
        c_search, c_filter_cat, c_filter_stat, c_sort = st.columns([2, 1, 1, 1])
        with c_search: search_query = st.text_input("🔍 Recherche", placeholder="Tâche...", label_visibility="collapsed")
        with c_filter_cat: filter_cat = st.selectbox("Catégorie", ["Toutes"] + CATEGORIES, label_visibility="collapsed")
        with c_filter_stat: filter_stat = st.selectbox("Statut", ["Tous", "À faire", "Faits"], label_visibility="collapsed")
        with c_sort: sort_by = st.selectbox("Tri", ["Priorité", "Date", "Échéance", "A-Z"], label_visibility="collapsed")

    # 3. LIST RENDERING
    items_show = active_list["items"]
    # ... filters ...
    if filter_cat != "Toutes": items_show = [i for i in items_show if i["category"] == filter_cat]
    if filter_stat == "À faire": items_show = [i for i in items_show if not i["done"]]
    elif filter_stat == "Faits": items_show = [i for i in items_show if i["done"]]
    
    if search_query:
        q = search_query.lower()
        items_show = [i for i in items_show if q in i["name"].lower() or q in i["note"].lower()]

    # ... sort ...
    if sort_by == "A-Z": items_show.sort(key=lambda x: x["name"].lower())
    elif sort_by == "Priorité": items_show.sort(key=lambda x: (-PRIORITY_MAP[x["priority"]], x["created_at"]))
    elif sort_by == "Échéance": items_show.sort(key=lambda x: (x.get("due_date") or "9999-12-31"))
    else: items_show.sort(key=lambda x: x["created_at"], reverse=True) # Default Date

    # Global Actions Bar
    if items_show:
        c_act1, c_act2, c_prog = st.columns([1, 1, 3])
        with c_act1:
            # Check if all currently shown items are done
            all_done = items_show and all(i["done"] for i in items_show)
            btn_label = "Tout décocher" if all_done else "Tout cocher"
            
            if st.button(btn_label, use_container_width=True):
                for i in items_show:
                    if all_done:
                        # Uncheck all
                        i["done"] = False
                    else:
                        # Check all (only add XP if it wasn't done before)
                        if not i["done"]:
                            i["done"] = True
                save_data()
                st.rerun()
        with c_act2:
             if st.button("🧹 Nettoyer", use_container_width=True, help="Supprimer les tâches terminées"):
                active_list["items"] = [i for i in active_list["items"] if not i["done"]]
                save_data()
                st.rerun()
        with c_prog:
            total = len(items_show)
            done = len([i for i in items_show if i["done"]])
            if total > 0:
                st.progress(done/total, f"{done}/{total}")

    st.divider()

    if not items_show:
        st.info("Aucune tâche ne correspond à vos critères.")

    for item in items_show:
        with st.container():
            # Compact Row
            c_chk, c_body, c_act = st.columns([0.5, 8, 1])
            
            with c_chk:
                is_done = st.checkbox(
                    "Done", 
                    value=item["done"], 
                    key=f"chk_{item['id']}", 
                    label_visibility="hidden",
                    on_change=update_item_status,
                    args=(item['id'], not item['done']) 
                )
                if is_done != item["done"]: 
                     # Fallback for sync
                     update_item_status(item['id'], is_done)
                     st.rerun()

            with c_body:
                # Top Row: Name + Badges
                title_style = f"~~{item['name']}~~" if item["done"] else f"**{item['name']}**"
                prio_emoji = PRIORITY_COLORS.get(item["priority"], "⚪")
                
                badges = []
                if item["qty"] > 1: badges.append(f"x{item['qty']}")
                badges.append(f"📂 {item['category']}")
                if item.get("due_date"):
                    is_late = item["due_date"] < date.today().isoformat() and not item["done"]
                    badges.append(f"{'🚨' if is_late else '📅'} {item['due_date']}")
                
                st.markdown(f"{prio_emoji} {title_style} <span style='color:grey; font-size:0.8em'> | {' • '.join(badges)}</span>", unsafe_allow_html=True)
                
                if item["note"]:
                    st.caption(f"📝 {item['note']}")

            with c_act:
                # POPOVER ACTIONS
                with st.popover("⚙️", use_container_width=True):
                    st.caption("Modifier")
                    with st.form(key=f"edit_{item['id']}"):
                        e_name = st.text_input("Nom", value=item["name"])
                        ec1, ec2 = st.columns(2)
                        with ec1: e_qty = st.number_input("Qté", 1, value=item["qty"])
                        with ec2: e_prio = st.selectbox("Priorité", PRIORITIES, index=PRIORITIES.index(item["priority"]))
                        
                        e_cat = st.selectbox("Catégorie", CATEGORIES, index=CATEGORIES.index(item["category"]) if item["category"] in CATEGORIES else 6)
                        e_note = st.text_area("Note", value=item["note"])
                        
                        if st.form_submit_button("Sauvegarder"):
                            update_item_details(item["id"], {
                                "name": e_name, 
                                "qty": e_qty, 
                                "priority": e_prio, 
                                "category": e_cat, 
                                "note": e_note
                            })
                            st.rerun()
                    
                    st.divider()
                    if st.button("🗑️ Supprimer", key=f"del_pop_{item['id']}", type="primary"):
                        delete_item(item["id"])
                        st.rerun()
            
            st.divider()

with tab_analytics:
    render_analytics(active_list["items"])

with tab_calendar:
    st.subheader("📅 Historique des achats")
    
    if "history" not in active_list:
        active_list["history"] = {}
        
    history_dates = sorted(list(active_list["history"].keys()), reverse=True)
    
    # Calendar Widget provided by date_input
    # Default to today or the most recent history date
    default_date = date.today()
    if history_dates:
        default_date = date.fromisoformat(history_dates[0])
        
    selected_date_obj = st.date_input(
        "Sélectionnez une date pour voir les archives",
        value=default_date,
        format="DD/MM/YYYY",
        min_value=date(2000, 1, 1),
        max_value=date(2030, 12, 31)
    )
    selected_date = selected_date_obj.isoformat()

    if selected_date in active_list["history"]:
        history_items = active_list["history"][selected_date]
        st.success(f"**{len(history_items)} articles archivés le {selected_date_obj.strftime('%d/%m/%Y')}**")
        
        # Calculate daily total if applicable or just show items
        for item in history_items:
            with st.container():
                    c_emoji, c_data = st.columns([0.5, 9])
                    status_icon = "✅" if item["done"] else "❌"
                    with c_emoji: st.write(status_icon)
                    with c_data:
                        st.write(f"**{item['name']}** (x{item['qty']}) - {item['category']}")
                        if item['note']:
                            st.caption(f"Note: {item['note']}")
        
        st.divider()
        if st.button("♻️ Restaurer ces articles", help="Remettre ces articles dans la liste courante"):
                active_list["items"].extend(history_items)
                # Optional: Remove from history after restore? 
                # del active_list["history"][selected_date] 
                save_data()
                st.toast("Articles restaurés !")
                st.rerun()
    else:
        st.info(f"Aucune archive trouvée pour le {selected_date_obj.strftime('%d/%m/%Y')}.")
        if history_dates:
            st.markdown("Dates disponibles :")
            st.markdown(", ".join([f"`{d}`" for d in history_dates]))

