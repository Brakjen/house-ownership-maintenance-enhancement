"""Norwegian (Nynorsk) user-facing strings.

Keys are dotted identifiers grouped by area. Add new keys here rather than
hardcoding text in templates so wording stays consistent (Constitution III).
"""

from __future__ import annotations

STRINGS: dict[str, str] = {
    # App / navigation
    "app.name": "HOME",
    "app.tagline": "Bustad, vedlikehald og forbetring",
    "nav.home": "Heim",
    "nav.property": "Eigedom",
    "nav.members": "Hushaldsmedlemmer",
    "nav.areas": "Område",
    "nav.logout": "Logg ut",
    # Common
    "common.save": "Lagre",
    "common.cancel": "Avbryt",
    "common.back": "Tilbake",
    "common.username": "Brukarnamn",
    "common.password": "Passord",
    "common.required": "Dette feltet er påkravd.",
    # Setup
    "setup.title": "Fyrste oppsett",
    "setup.intro": "Lag kontoen din for å ta i bruk HOME.",
    "setup.submit": "Opprett konto",
    "setup.confirm_password": "Gjenta passord",
    "setup.recovery_title": "Ta vare på gjenopprettingskoden",
    "setup.recovery_intro": (
        "Dette er den einaste gongen koden blir vist. Lagre han trygt, "
        "til dømes i ein passordforvaltar. Han trengst for å tilbakestille passordet."
    ),
    "setup.recovery_continue": "Eg har lagra koden",
    # Login
    "login.title": "Logg inn",
    "login.submit": "Logg inn",
    "login.forgot": "Gløymt passordet?",
    "login.error": "Feil brukarnamn eller passord.",
    "login.locked": "Kontoen er mellombels låst. Prøv igjen seinare.",
    # Reset
    "reset.title": "Tilbakestill passord",
    "reset.intro": "Skriv inn gjenopprettingskoden og eit nytt passord.",
    "reset.recovery_code": "Gjenopprettingskode",
    "reset.new_password": "Nytt passord",
    "reset.submit": "Tilbakestill passord",
    "reset.error": "Ugyldig gjenopprettingskode.",
    "reset.done": "Passordet er oppdatert. Du kan logge inn.",
    # Validation
    "error.password_too_short": "Passordet må ha minst 12 teikn.",
    "error.password_mismatch": "Passorda er ikkje like.",
    "error.username_required": "Brukarnamn er påkravd.",
    "error.name_required": "Namn er påkravd.",
    # Dashboard
    "dash.title": "Oversikt",
    "dash.welcome": "Velkomen heim.",
    "dash.property_link": "Rediger eigedomsprofilen",
    "dash.members_link": "Handsam hushaldsmedlemmer",
    "dash.areas_link": "Handsam område",
    # Property profile
    "profile.title": "Eigedomsprofil",
    "profile.intro": "Skildre huset og eigedomen. Alle felt er valfrie.",
    "profile.saved": "Profilen er lagra.",
    "profile.description": "Skildring",
    "profile.address": "Adresse",
    "profile.house_type": "Hustype",
    "profile.construction_year": "Byggeår",
    "profile.construction_methods": "Byggemåtar",
    "profile.construction_materials": "Byggematerialar",
    "profile.roof": "Tak",
    "profile.foundation_drainage": "Grunnmur og drenering",
    "profile.exterior": "Utvendig",
    "profile.heating": "Oppvarming",
    "profile.electrical": "Elektrisk anlegg",
    "profile.plumbing": "Røyranlegg",
    "profile.ventilation": "Ventilasjon",
    "profile.renovations": "Renoveringar",
    "profile.known_problems": "Kjende problem",
    "profile.notes": "Notat",
    # Household members
    "members.title": "Hushaldsmedlemmer",
    "members.add": "Legg til medlem",
    "members.edit": "Rediger medlem",
    "members.name": "Namn",
    "members.relation": "Relasjon",
    "members.notes": "Notat",
    "members.archive": "Arkiver",
    "members.unarchive": "Hent fram att",
    "members.archived": "Arkiverte",
    # Property areas
    "areas.title": "Område",
    "areas.add": "Legg til område",
    "areas.name": "Namn",
    "areas.archive": "Arkiver",
    "areas.unarchive": "Hent fram att",
    "areas.archived": "Arkiverte område",
    # Attachments
    "attach.title": "Vedlegg",
    "attach.file": "Fil",
    "attach.upload": "Last opp",
    "attach.delete": "Slett",
    "attach.bad_type": "Filtypen er ikkje støtta.",
    "attach.too_large": "Fila er for stor (maks 25 MB).",
}
