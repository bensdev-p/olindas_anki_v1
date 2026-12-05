"""Create a disposable Anki base folder with one profile, no sync, and a few plain cards."""
import os
import sys

from anki.collection import Collection
from aqt.profiles import ProfileManager

base = os.path.abspath(sys.argv[1])
os.makedirs(os.path.join(base, "addons21"), exist_ok=True)
pm = ProfileManager(ProfileManager.get_created_base_folder(base))
pm.setupMeta()
pm.create("Test")
pm.load("Test")
pm.profile["autoSync"] = False
pm.profile["syncKey"] = None
pm.meta["firstRun"] = False
pm.meta["defaultLang"] = "en_US"
for setter in ("set_check_for_addon_updates", "set_update_check"):
    if hasattr(pm, setter):
        getattr(pm, setter)(False)
pm.save()
os.makedirs(os.path.join(base, "Test"), exist_ok=True)
col = Collection(os.path.join(base, "Test", "collection.anki2"))
basic = col.models.by_name("Basic")
did = col.decks.id("Plain Cards")
for front, back in [("Normal pacemaker of the heart?", "SA node"), ("Insulin is made by which cells?", "Pancreatic β cells"),
                    ("Nerve to the diaphragm?", "Phrenic nerve (C3–C5)")] * 15:
    n = col.new_note(basic)
    n["Front"], n["Back"] = front, back
    col.add_note(n, did)
col.close()
print("ok", base)
