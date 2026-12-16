"""Sequence diagram 2: matching, ownership verification and collection.

Uses the drawing code of sequence diagram 1.
Run:  python diagrams/sequence_2_matching_verification_collection.py
"""
import sequence_1_found_item_registration as seq

seq.NAME = "sequence_2_matching_verification_collection"
seq.PARTS = ["Owner", "Mobile App", "Backend Server", "Database", "AI Matching Service", "Smart Locker (ESP32)",
             "Administrator"]
O, A, B, D, AI, L, AD = range(7)

seq.EV = [
    ("self", B, "Found item's facts confirmed"),
    ("msg", B, D, "Get open lost reports (same category)"),
    ("ret", D, B, "Candidates: answers and photos"),
    ("self", B, "Compare answers with item facts"),
    ("frame", "opt", "[owner added a photo]", B, AI),
    ("msg", B, AI, "Compare photos"),
    ("self", AI, "CNN vectors + cosine similarity"),
    ("ret", AI, B, "Image scores"),
    ("end",),
    ("msg", B, D, "Save ranked matches"),
    ("msg", B, A, "Possible-match notification"),
    ("ret", A, O, "Show notification"),
    ("msg", O, A, "Start verification"),
    ("msg", A, B, "Request questions"),
    ("msg", B, D, "Get facts not used in matching"),
    ("ret", D, B, "Item facts"),
    ("ret", B, A, "Questions with answer lists"),
    ("frame", "loop", "[until decided or no questions left]", O, D),
    ("msg", O, A, "Choose an answer"),
    ("msg", A, B, "Send answer"),
    ("self", B, "Compare by fixed rules"),
    ("msg", B, D, "Save answer and verdict"),
    ("end",),
    ("frame", "alt", "[enough matches, no key mismatch]", O, AD),
    ("msg", B, D, "Approve claim"),
    ("else", "[mismatch on a key fact]"),
    ("msg", B, D, "Reject claim"),
    ("else", "[unclear, or several claims]"),
    ("msg", B, AD, "Forward claim for review"),
    ("ret", AD, B, "Decision (approve / reject)"),
    ("msg", B, D, "Save decision"),
    ("end",),
    ("msg", B, A, "Notify result"),
    ("ret", A, O, "Show result"),
    ("frame", "opt", "[claim approved]", O, L),
    ("msg", O, A, "Scan locker QR code"),
    ("msg", A, B, "Request unlock (locker code)"),
    ("msg", B, D, "Check claim and locker"),
    ("ret", D, B, "Valid"),
    ("msg", B, L, "unlock(locker, T)"),
    ("ret", L, B, "Unlocked"),
    ("msg", B, D, "Log event, mark collected"),
    ("ret", B, A, "Locker opened"),
    ("msg", O, L, "Take item and close door"),
    ("msg", B, A, "Thank-you notice to Finder"),
    ("end",),
]

if __name__ == "__main__":
    items, w, h, bottom = seq.draw()
    seq.drawio(items, w, h, bottom)
    path = seq.OUT / f"{seq.NAME}.drawio"
    path.write_text(path.read_text(encoding="utf-8").replace('name="Found Item Registration"',
                                                            'name="Matching, Verification, Collection"'), encoding="utf-8")
    print(f"{seq.NAME}: {w}x{h}")
