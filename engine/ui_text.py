"""Texts of the dashboard screens, in English, French and German (used by app.py)."""

UI = {
    "subtitle": {"en": "From client documents to a one-page first meeting brief, for private banking in France and Luxembourg. Fictional demo data only.",
                 "fr": "Des documents du client à une note de premier rendez-vous d'une page, pour la banque privée en France et au Luxembourg. Données fictives uniquement.",
                 "de": "Von Kundendokumenten zur einseitigen Notiz für das Erstgespräch, für Private Banking in Frankreich und Luxemburg. Nur fiktive Demodaten."},
    "language": {"en": "Language", "fr": "Langue", "de": "Sprache"},
    "clients": {"en": "Clients", "fr": "Clients", "de": "Kunden"},
    "search": {"en": "Search a client", "fr": "Rechercher un client", "de": "Kunde suchen"},
    "no_match": {"en": "No client found.", "fr": "Aucun client trouvé.", "de": "Kein Kunde gefunden."},
    "add_client": {"en": "➕ Add a client", "fr": "➕ Ajouter un client", "de": "➕ Kunde hinzufügen"},
    "added": {"en": "added by you", "fr": "ajouté par vous", "de": "von Ihnen hinzugefügt"},
    "demo_note": {"en": "Public demo: the AI is off, so it costs nothing. Clients you add stay only in this browser tab: download the client file to keep them.",
                  "fr": "Démo publique : l'IA est désactivée, donc aucun coût. Les clients ajoutés restent seulement dans cet onglet : téléchargez le fichier client pour les garder.",
                  "de": "Öffentliche Demo: Die KI ist aus, es entstehen keine Kosten. Hinzugefügte Kunden bleiben nur in diesem Browser-Tab: Kundendatei herunterladen, um sie zu behalten."},
    "unlock": {"en": "Owner password (unlocks the AI)", "fr": "Mot de passe propriétaire (active l'IA)",
               "de": "Besitzer-Passwort (schaltet die KI frei)"},
    "ai_on": {"en": "AI is on.", "fr": "IA activée.", "de": "KI ist an."},
    "form": {"en": "Client form", "fr": "Fiche client", "de": "Kundenformular"},
    "form_help": {"en": "Facts that are not on the documents. Try changing an age or a country.",
                  "fr": "Informations absentes des documents. Essayez de changer un âge ou un pays.",
                  "de": "Angaben, die nicht in den Dokumenten stehen. Ändern Sie z. B. ein Alter oder ein Land."},
    "name": {"en": "Name", "fr": "Nom", "de": "Name"},
    "age": {"en": "Age", "fr": "Âge", "de": "Alter"},
    "nationalities": {"en": "Nationalities", "fr": "Nationalités", "de": "Staatsangehörigkeiten"},
    "residence": {"en": "Country of residence", "fr": "Pays de résidence", "de": "Wohnsitzland"},
    "work": {"en": "Country of work", "fr": "Pays de travail", "de": "Arbeitsland"},
    "no_work": {"en": "Not working / retired", "fr": "Sans activité / retraité", "de": "Nicht erwerbstätig / Rente"},
    "children": {"en": "Children", "fr": "Enfants", "de": "Kinder"},
    "code": {"en": "View the code on GitHub", "fr": "Voir le code sur GitHub", "de": "Code auf GitHub ansehen"},
    # tabs
    "t_overview": {"en": "🏠 Overview", "fr": "🏠 Synthèse", "de": "🏠 Überblick"},
    "t_flags": {"en": "🚩 Advisor flags", "fr": "🚩 Alertes conseiller", "de": "🚩 Berater-Hinweise"},
    "t_brief": {"en": "📝 Meeting brief", "fr": "📝 Note de rendez-vous", "de": "📝 Gesprächsnotiz"},
    "t_checks": {"en": "✅ Number checks", "fr": "✅ Contrôles", "de": "✅ Prüfungen"},
    "t_data": {"en": "📄 Documents & data", "fr": "📄 Documents et données", "de": "📄 Dokumente & Daten"},
    "t_sources": {"en": "📚 Sources", "fr": "📚 Sources", "de": "📚 Quellen"},
    "t_how": {"en": "⚙️ How it works", "fr": "⚙️ Fonctionnement", "de": "⚙️ So funktioniert es"},
    # overview
    "household": {"en": "Household", "fr": "Foyer", "de": "Haushalt"},
    "years": {"en": "years old", "fr": "ans", "de": "Jahre"},
    "lives_in": {"en": "lives in", "fr": "réside en/au", "de": "wohnt in"},
    "works_in": {"en": "works in", "fr": "travaille en/au", "de": "arbeitet in"},
    "family": {"en": "Family", "fr": "Famille", "de": "Familie"},
    "couple": {"en": "Couple", "fr": "Couple", "de": "Paar"},
    "single": {"en": "Single", "fr": "Célibataire", "de": "Alleinstehend"},
    "tax_parts": {"en": "tax parts", "fr": "parts fiscales", "de": "Steueranteile"},
    "key_numbers": {"en": "Key numbers", "fr": "Chiffres clés", "de": "Kennzahlen"},
    "k_assets": {"en": "Total assets", "fr": "Patrimoine total", "de": "Gesamtvermögen"},
    "k_income": {"en": "Taxable income", "fr": "Revenu imposable", "de": "Zu verst. Einkommen"},
    "k_tmi": {"en": "Marginal tax rate", "fr": "Tranche marginale", "de": "Grenzsteuersatz"},
    "k_tmi_help": {"en": "Rate on the last euro earned, from the 2026 French tax brackets. Simplified: ignores the family quotient cap.",
                   "fr": "Taux appliqué au dernier euro gagné, selon le barème 2026. Simplifié : ignore le plafonnement du quotient familial.",
                   "de": "Satz auf den letzten verdienten Euro, nach dem französischen Tarif 2026. Vereinfacht: ohne Deckelung des Familienquotienten."},
    "k_per": {"en": "Unused PER room", "fr": "Plafond PER disponible", "de": "Ungenutzter PER-Spielraum"},
    "k_per_help": {"en": "From the 'plafond épargne retraite' box on the tax notice.",
                   "fr": "Case « plafond épargne retraite » de l'avis d'impôt.",
                   "de": "Aus dem Feld „plafond épargne retraite“ im Steuerbescheid."},
    "k_cash": {"en": "Cash share", "fr": "Part de liquidités", "de": "Bargeldanteil"},
    "k_stock": {"en": "Largest single stock", "fr": "Plus grosse action", "de": "Größte Einzelaktie"},
    "chart_accounts": {"en": "Assets by type of account", "fr": "Patrimoine par type de compte",
                       "de": "Vermögen nach Kontoart"},
    "chart_classes": {"en": "Assets by asset class", "fr": "Patrimoine par classe d'actifs",
                      "de": "Vermögen nach Anlageklasse"},
    "total": {"en": "Total", "fr": "Total", "de": "Gesamt"},
    "top_topics": {"en": "Top topics for the first meeting", "fr": "Principaux sujets du premier rendez-vous",
                   "de": "Wichtigste Themen für das Erstgespräch"},
    "more_flags": {"en": "And {n} more in the Advisor flags tab.", "fr": "Et {n} de plus dans l'onglet Alertes.",
                   "de": "Und {n} weitere im Tab Berater-Hinweise."},
    "save_file": {"en": "💾 Download client file", "fr": "💾 Télécharger le fichier client",
                  "de": "💾 Kundendatei herunterladen"},
    # flags
    "flags_caption": {"en": "Fixed rules written in Python, no AI. Same client = same flags, every time. Each flag shows the client's numbers and the source of every threshold.",
                      "fr": "Règles fixes écrites en Python, sans IA. Même client = mêmes alertes, à chaque fois. Chaque alerte montre les chiffres du client et la source de chaque seuil.",
                      "de": "Feste Regeln in Python, ohne KI. Gleicher Kunde = gleiche Hinweise, jedes Mal. Jeder Hinweis zeigt die Zahlen des Kunden und die Quelle jeder Schwelle."},
    "why": {"en": "Why this flag", "fr": "Pourquoi cette alerte", "de": "Warum dieser Hinweis"},
    "discuss": {"en": "What to discuss", "fr": "À aborder", "de": "Was besprechen"},
    "sources_lbl": {"en": "Sources", "fr": "Sources", "de": "Quellen"},
    "HIGH": {"en": "HIGH", "fr": "HAUTE", "de": "HOCH"},
    "MEDIUM": {"en": "MEDIUM", "fr": "MOYENNE", "de": "MITTEL"},
    "LOW": {"en": "LOW", "fr": "BASSE", "de": "NIEDRIG"},
    "no_flags": {"en": "No flag for this client.", "fr": "Aucune alerte pour ce client.", "de": "Kein Hinweis für diesen Kunden."},
    # brief
    "brief_example": {"en": "Public demo: this is the brief the AI writes for this client, prepared in advance (the AI is off on this website, so it costs nothing).",
                      "fr": "Démo publique : voici la note que l'IA rédige pour ce client, préparée à l'avance (l'IA est désactivée sur ce site, donc aucun coût).",
                      "de": "Öffentliche Demo: So schreibt die KI die Notiz für diesen Kunden, vorab erstellt (die KI ist auf dieser Website aus, daher keine Kosten)."},
    "brief_quick": {"en": "Quick brief made from a template, without AI (free). Unlock the AI for a better written brief.",
                    "fr": "Note rapide générée à partir d'un modèle, sans IA (gratuit). Activez l'IA pour une note mieux rédigée.",
                    "de": "Kurznotiz aus einer Vorlage, ohne KI (kostenlos). KI freischalten für eine besser formulierte Notiz."},
    "brief_ai": {"en": "✨ Write the brief with AI", "fr": "✨ Rédiger la note avec l'IA", "de": "✨ Notiz mit KI schreiben"},
    "writing": {"en": "The AI is writing the brief...", "fr": "L'IA rédige la note...", "de": "Die KI schreibt die Notiz..."},
    "pdf": {"en": "⬇️ Download PDF", "fr": "⬇️ Télécharger le PDF", "de": "⬇️ PDF herunterladen"},
    "text": {"en": "⬇️ Download text", "fr": "⬇️ Télécharger le texte", "de": "⬇️ Text herunterladen"},
    # checks
    "checks_caption": {"en": "The AI can misread a number. These checks redo the documents' own math, so a mistake is caught before it reaches the advisor.",
                       "fr": "L'IA peut mal lire un chiffre. Ces contrôles refont les calculs des documents, pour détecter une erreur avant qu'elle n'arrive au conseiller.",
                       "de": "Die KI kann eine Zahl falsch lesen. Diese Prüfungen rechnen die Dokumente nach, damit ein Fehler erkannt wird, bevor er beim Berater ankommt."},
    # data
    "originals": {"en": "The original documents (fictional). This is what the AI reads:",
                  "fr": "Les documents d'origine (fictifs). C'est ce que l'IA lit :",
                  "de": "Die Originaldokumente (fiktiv). Das liest die KI:"},
    "doc_avis": {"en": "📄 Tax notice (PDF)", "fr": "📄 Avis d'impôt (PDF)", "de": "📄 Steuerbescheid (PDF)"},
    "doc_stmt": {"en": "📄 Bank statement (PDF)", "fr": "📄 Relevé bancaire (PDF)", "de": "📄 Kontoauszug (PDF)"},
    "extracted": {"en": "What the AI extracts into fixed forms:", "fr": "Ce que l'IA extrait dans des formulaires fixes :",
                  "de": "Was die KI in feste Formulare überträgt:"},
    "tax_notice": {"en": "Tax notice", "fr": "Avis d'impôt", "de": "Steuerbescheid"},
    "accounts": {"en": "Accounts and positions", "fr": "Comptes et positions", "de": "Konten und Positionen"},
    "field": {"en": "Field", "fr": "Champ", "de": "Feld"},
    "value": {"en": "Value", "fr": "Valeur", "de": "Wert"},
    # sources
    "sources_caption": {"en": "Every number the engine uses. law = fixed by law. policy = our own choice, which we must be able to explain. Numbers are changed in one file: engine/sources.py. Descriptions are in English.",
                        "fr": "Chaque chiffre utilisé. law = fixé par la loi. policy = notre propre choix, à savoir justifier. Les chiffres se modifient dans un seul fichier : engine/sources.py. Descriptions en anglais.",
                        "de": "Jede verwendete Zahl. law = gesetzlich festgelegt. policy = unsere eigene Wahl, die begründet werden muss. Zahlen werden in einer Datei geändert: engine/sources.py. Beschreibungen auf Englisch."},
    "brackets": {"en": "2026 French income tax brackets (2025 income, per tax part)",
                 "fr": "Barème 2026 de l'impôt sur le revenu (revenus 2025, par part)",
                 "de": "Französischer Einkommensteuertarif 2026 (Einkommen 2025, pro Steueranteil)"},
    "country_table": {"en": "Country table", "fr": "Table pays", "de": "Ländertabelle"},
    "ready": {"en": "✅ ready", "fr": "✅ prêt", "de": "✅ fertig"},
    "to_research": {"en": "🔎 to research (phase 2)", "fr": "🔎 à étudier (phase 2)", "de": "🔎 zu recherchieren (Phase 2)"},
    # add client
    "add_title": {"en": "Add a client", "fr": "Ajouter un client", "de": "Kunden hinzufügen"},
    "add_intro": {"en": "Choose how to bring in the client's information. Use fictional data only: never put real client documents on a public website.",
                  "fr": "Choisissez comment saisir les informations du client. Utilisez uniquement des données fictives : jamais de vrais documents clients sur un site public.",
                  "de": "Wählen Sie, wie die Kundendaten erfasst werden. Nur fiktive Daten verwenden: niemals echte Kundendokumente auf einer öffentlichen Website."},
    "m_upload": {"en": "📄 Upload documents (AI reads them)", "fr": "📄 Importer des documents (lus par l'IA)",
                 "de": "📄 Dokumente hochladen (KI liest sie)"},
    "m_type": {"en": "⌨️ Type the numbers (free)", "fr": "⌨️ Saisir les chiffres (gratuit)", "de": "⌨️ Zahlen eintippen (kostenlos)"},
    "m_file": {"en": "📂 Open a saved client file", "fr": "📂 Ouvrir un fichier client", "de": "📂 Kundendatei öffnen"},
    "ai_locked": {"en": "Reading PDFs needs the AI, which is locked on the public demo (it would cost money). Use 'Type the numbers' (free), or unlock the AI with the owner password in the sidebar.",
                  "fr": "La lecture des PDF nécessite l'IA, verrouillée sur la démo publique (elle coûte de l'argent). Utilisez « Saisir les chiffres » (gratuit), ou activez l'IA avec le mot de passe propriétaire.",
                  "de": "Das Lesen von PDFs braucht die KI, die in der öffentlichen Demo gesperrt ist (sie kostet Geld). „Zahlen eintippen“ nutzen (kostenlos) oder die KI mit dem Besitzer-Passwort freischalten."},
    "read_ai": {"en": "Read the documents with AI", "fr": "Lire les documents avec l'IA", "de": "Dokumente mit KI lesen"},
    "reading": {"en": "The AI is reading the documents...", "fr": "L'IA lit les documents...", "de": "Die KI liest die Dokumente..."},
    "people_table": {"en": "People in the household (one line per person). Countries as codes: FR, LU, US, CH, BE, DE...",
                     "fr": "Personnes du foyer (une ligne par personne). Pays en codes : FR, LU, US, CH, BE, DE...",
                     "de": "Personen im Haushalt (eine Zeile pro Person). Länder als Codes: FR, LU, US, CH, BE, DE..."},
    "avis_section": {"en": "Tax notice (avis d'impôt): copy the numbers from the document",
                     "fr": "Avis d'impôt : recopier les chiffres du document",
                     "de": "Steuerbescheid (avis d'impôt): Zahlen aus dem Dokument übernehmen"},
    "stmt_section": {"en": "Bank statement: one line per account, then one line per position",
                     "fr": "Relevé bancaire : une ligne par compte, puis une ligne par position",
                     "de": "Kontoauszug: eine Zeile pro Konto, dann eine Zeile pro Position"},
    "positions_help": {"en": "Positions (shares, funds...) inside accounts. 'Account' must match an account name above.",
                       "fr": "Positions (actions, fonds...) dans les comptes. « Compte » doit correspondre à un nom de compte ci-dessus.",
                       "de": "Positionen (Aktien, Fonds...) in den Konten. „Konto“ muss einem Kontonamen oben entsprechen."},
    "bank": {"en": "Bank name", "fr": "Nom de la banque", "de": "Name der Bank"},
    "save_client": {"en": "Save client", "fr": "Enregistrer le client", "de": "Kunden speichern"},
    "saved": {"en": "Client added. Select it in the list on the left.", "fr": "Client ajouté. Sélectionnez-le dans la liste à gauche.",
              "de": "Kunde hinzugefügt. Links in der Liste auswählen."},
    "error": {"en": "Something is missing or wrong: {e}", "fr": "Il manque une information ou une erreur : {e}",
              "de": "Etwas fehlt oder ist falsch: {e}"},
    "file_help": {"en": "A client file (.json) you downloaded before with 'Download client file'.",
                  "fr": "Un fichier client (.json) téléchargé auparavant avec « Télécharger le fichier client ».",
                  "de": "Eine Kundendatei (.json), die Sie zuvor mit „Kundendatei herunterladen“ gespeichert haben."},
    "back": {"en": "← Back to clients", "fr": "← Retour aux clients", "de": "← Zurück zu den Kunden"},
}

ACCOUNT_LABELS = {
    "compte_courant": {"en": "Current account", "fr": "Compte courant", "de": "Girokonto"},
    "livret": {"en": "Savings accounts", "fr": "Livrets d'épargne", "de": "Sparkonten"},
    "compte_titres": {"en": "Securities account", "fr": "Compte-titres", "de": "Depot"},
    "pea": {"en": "PEA", "fr": "PEA", "de": "PEA"},
    "assurance_vie": {"en": "Assurance-vie", "fr": "Assurance-vie", "de": "Assurance-vie"},
    "per": {"en": "PER (retirement)", "fr": "PER (retraite)", "de": "PER (Altersvorsorge)"},
    "other": {"en": "Other", "fr": "Autre", "de": "Sonstige"},
}

CLASS_LABELS = {
    "cash": {"en": "Cash", "fr": "Liquidités", "de": "Bargeld"},
    "fonds_euros": {"en": "Fonds euros (guaranteed)", "fr": "Fonds euros (garanti)", "de": "Fonds euros (garantiert)"},
    "bond": {"en": "Bonds", "fr": "Obligations", "de": "Anleihen"},
    "fund": {"en": "Funds / ETFs", "fr": "Fonds / ETF", "de": "Fonds / ETFs"},
    "equity": {"en": "Single stocks", "fr": "Actions en direct", "de": "Einzelaktien"},
    "other": {"en": "Other", "fr": "Autre", "de": "Sonstige"},
}

STEPS = {
    "en": [("1. Read", "py", "Take the text out of the PDF (pdfplumber)."),
           ("2. Extract", "ai", "Claude fills fixed forms (strict JSON schema). It only reads, never decides."),
           ("3. Check", "py", "Redo the documents' own math to catch AI mistakes. This client: {checks}."),
           ("4. Flag", "py", "8 fixed rules with sourced thresholds find the topics. This client: {flags} flags."),
           ("5. Write", "ai", "Claude turns facts and flags into a one-page brief. No new numbers, no new advice.")],
    "fr": [("1. Lire", "py", "Extraire le texte du PDF (pdfplumber)."),
           ("2. Extraire", "ai", "Claude remplit des formulaires fixes (schéma JSON strict). Il lit, il ne décide jamais."),
           ("3. Contrôler", "py", "Refaire les calculs des documents pour détecter les erreurs de l'IA. Ce client : {checks}."),
           ("4. Alerter", "py", "8 règles fixes aux seuils sourcés trouvent les sujets. Ce client : {flags} alertes."),
           ("5. Rédiger", "ai", "Claude transforme faits et alertes en une note d'une page. Aucun nouveau chiffre, aucun nouveau conseil.")],
    "de": [("1. Lesen", "py", "Den Text aus dem PDF holen (pdfplumber)."),
           ("2. Extrahieren", "ai", "Claude füllt feste Formulare (striktes JSON-Schema). Es liest nur, entscheidet nie."),
           ("3. Prüfen", "py", "Die Rechnungen der Dokumente nachrechnen, um KI-Fehler zu finden. Dieser Kunde: {checks}."),
           ("4. Hinweisen", "py", "8 feste Regeln mit belegten Schwellen finden die Themen. Dieser Kunde: {flags} Hinweise."),
           ("5. Schreiben", "ai", "Claude macht aus Fakten und Hinweisen eine einseitige Notiz. Keine neuen Zahlen, keine neue Beratung.")],
}

HOW = {
    "en": {
        "problem_t": "The problem",
        "problem": "Before a first meeting, a junior banker reads the client's tax notice and bank statements, copies the numbers into Excel and writes notes for the advisor. It takes hours, and copy mistakes are common. This engine does it in about a minute, and shows its work.",
        "steps_t": "The 5 steps",
        "why_t": "Why the advice is NOT done by AI",
        "why": """- **Same answer every time.** A rule gives the same flag for the same client. An AI can vary.
- **Explainable.** A bank must explain every recommendation to the client and to compliance. Each flag shows the client's numbers and the law or policy behind it.
- **Testable.** Each rule has automatic tests. If someone breaks a rule, a test fails.
- **Easy to update.** When a law changes, one number changes in one file, with its new source.

The AI is used only where it is strong: reading messy documents and writing clear text.""",
        "add_t": "How to add a client",
        "add": """- **Upload documents:** the AI reads the tax notice and the bank statement (needs the AI, so it is locked on the public demo).
- **Type the numbers:** copy the numbers from the documents into a form. Free, no AI.
- **Open a saved client file:** every client can be downloaded as a small file and opened again later.""",
        "limits_t": "Known limits",
        "limits": """- Scanned PDFs (photos) need OCR, not added yet.
- The marginal rate ignores the family quotient cap (simplification).
- Sample documents are simplified fictional layouts, not real DGFiP forms.
- A tool to prepare a meeting, not investment advice. The advisor decides.""",
        "built_t": "Built with",
    },
    "fr": {
        "problem_t": "Le problème",
        "problem": "Avant un premier rendez-vous, un junior lit l'avis d'impôt et les relevés bancaires du client, recopie les chiffres dans Excel et rédige des notes pour le conseiller. Cela prend des heures, et les erreurs de recopie sont fréquentes. Cet outil le fait en une minute environ, et montre son travail.",
        "steps_t": "Les 5 étapes",
        "why_t": "Pourquoi le conseil n'est PAS fait par l'IA",
        "why": """- **Toujours la même réponse.** Une règle donne la même alerte pour le même client. Une IA peut varier.
- **Explicable.** Une banque doit justifier chaque recommandation au client et à la conformité. Chaque alerte montre les chiffres du client et la loi ou la règle interne qui la fonde.
- **Testable.** Chaque règle a des tests automatiques. Si quelqu'un casse une règle, un test échoue.
- **Facile à mettre à jour.** Quand une loi change, un seul chiffre change dans un seul fichier, avec sa nouvelle source.

L'IA est utilisée uniquement là où elle est forte : lire des documents désordonnés et rédiger un texte clair.""",
        "add_t": "Comment ajouter un client",
        "add": """- **Importer des documents :** l'IA lit l'avis d'impôt et le relevé bancaire (nécessite l'IA, donc verrouillé sur la démo publique).
- **Saisir les chiffres :** recopier les chiffres des documents dans un formulaire. Gratuit, sans IA.
- **Ouvrir un fichier client :** chaque client peut être téléchargé sous forme de petit fichier et rouvert plus tard.""",
        "limits_t": "Limites connues",
        "limits": """- Les PDF scannés (photos) nécessitent l'OCR, pas encore ajouté.
- La tranche marginale ignore le plafonnement du quotient familial (simplification).
- Les documents d'exemple sont des maquettes fictives simplifiées, pas de vrais formulaires DGFiP.
- Un outil pour préparer un rendez-vous, pas un conseil en investissement. Le conseiller décide.""",
        "built_t": "Technologies",
    },
    "de": {
        "problem_t": "Das Problem",
        "problem": "Vor einem Erstgespräch liest ein Junior den Steuerbescheid und die Kontoauszüge des Kunden, überträgt die Zahlen in Excel und schreibt Notizen für den Berater. Das dauert Stunden, und Übertragungsfehler sind häufig. Dieses Tool erledigt das in etwa einer Minute und zeigt seinen Rechenweg.",
        "steps_t": "Die 5 Schritte",
        "why_t": "Warum die Beratung NICHT von der KI kommt",
        "why": """- **Immer dieselbe Antwort.** Eine Regel gibt für denselben Kunden denselben Hinweis. Eine KI kann variieren.
- **Erklärbar.** Eine Bank muss jede Empfehlung gegenüber Kunde und Compliance begründen. Jeder Hinweis zeigt die Zahlen des Kunden und das Gesetz oder die interne Regel dahinter.
- **Testbar.** Jede Regel hat automatische Tests. Wird eine Regel beschädigt, schlägt ein Test fehl.
- **Leicht zu aktualisieren.** Ändert sich ein Gesetz, ändert sich eine Zahl in einer Datei, mit neuer Quelle.

Die KI wird nur dort eingesetzt, wo sie stark ist: unordentliche Dokumente lesen und klare Texte schreiben.""",
        "add_t": "So fügen Sie einen Kunden hinzu",
        "add": """- **Dokumente hochladen:** Die KI liest Steuerbescheid und Kontoauszug (braucht die KI, daher in der öffentlichen Demo gesperrt).
- **Zahlen eintippen:** Die Zahlen aus den Dokumenten in ein Formular übertragen. Kostenlos, ohne KI.
- **Kundendatei öffnen:** Jeder Kunde kann als kleine Datei heruntergeladen und später wieder geöffnet werden.""",
        "limits_t": "Bekannte Grenzen",
        "limits": """- Gescannte PDFs (Fotos) brauchen OCR, noch nicht eingebaut.
- Der Grenzsteuersatz ignoriert die Deckelung des Familienquotienten (Vereinfachung).
- Die Beispieldokumente sind vereinfachte fiktive Layouts, keine echten DGFiP-Formulare.
- Ein Werkzeug zur Gesprächsvorbereitung, keine Anlageberatung. Der Berater entscheidet.""",
        "built_t": "Technik",
    },
}

# ---------------------------------------------------------------------------
# Extra texts for the "Add a client" form, the sample client names and the rules table
# ---------------------------------------------------------------------------
UI.update({
    "household_name": {"en": "Client name (shown in the list)", "fr": "Nom du client (affiché dans la liste)",
                       "de": "Kundenname (in der Liste angezeigt)"},
    "fam_situation": {"en": "Family situation", "fr": "Situation de famille", "de": "Familienstand"},
    "parts": {"en": "Tax parts (nombre de parts)", "fr": "Nombre de parts", "de": "Steueranteile (nombre de parts)"},
    "year": {"en": "Income year", "fr": "Année des revenus", "de": "Einkommensjahr"},
    "col_name": {"en": "Name", "fr": "Nom", "de": "Name"},
    "col_age": {"en": "Age", "fr": "Âge", "de": "Alter"},
    "col_nat": {"en": "Nationalities (e.g. FR, US)", "fr": "Nationalités (ex. FR, US)", "de": "Staatsangeh. (z. B. FR, US)"},
    "col_res": {"en": "Lives in", "fr": "Réside en", "de": "Wohnt in"},
    "col_work": {"en": "Works in (empty = retired)", "fr": "Travaille en (vide = retraité)", "de": "Arbeitet in (leer = Rente)"},
    "col_account": {"en": "Account", "fr": "Compte", "de": "Konto"},
    "col_type": {"en": "Type", "fr": "Type", "de": "Art"},
    "col_owner": {"en": "Owner", "fr": "Titulaire", "de": "Inhaber"},
    "col_open": {"en": "Opened (YYYY-MM-DD)", "fr": "Ouvert le (AAAA-MM-JJ)", "de": "Eröffnet (JJJJ-MM-TT)"},
    "col_total": {"en": "Total value €", "fr": "Valeur totale €", "de": "Gesamtwert €"},
    "col_cash": {"en": "Cash inside €", "fr": "Liquidités dans le compte €", "de": "Bargeld im Konto €"},
    "col_position": {"en": "Position", "fr": "Position", "de": "Position"},
    "col_class": {"en": "Asset class", "fr": "Classe d'actifs", "de": "Anlageklasse"},
    "col_value": {"en": "Value €", "fr": "Valeur €", "de": "Wert €"},
    "col_cost": {"en": "Cost €", "fr": "Prix de revient €", "de": "Einstandswert €"},
    "stmt_date": {"en": "Statement date", "fr": "Date du relevé", "de": "Datum des Auszugs"},
    "computed_total": {"en": "Total of all accounts: {total}", "fr": "Total de tous les comptes : {total}",
                       "de": "Summe aller Konten: {total}"},
    "upload_avis": {"en": "Tax notice (avis d'impôt), PDF", "fr": "Avis d'impôt, PDF", "de": "Steuerbescheid (avis d'impôt), PDF"},
    "upload_stmt": {"en": "Bank / portfolio statement, PDF", "fr": "Relevé bancaire / de portefeuille, PDF",
                    "de": "Bank- / Depotauszug, PDF"},
    "upload_people": {"en": "Then tell us who the clients are (this is not on the documents):",
                      "fr": "Puis indiquez qui sont les clients (ce n'est pas sur les documents) :",
                      "de": "Dann angeben, wer die Kunden sind (steht nicht in den Dokumenten):"},
    "not_both": {"en": "Please upload both documents.", "fr": "Veuillez importer les deux documents.",
                 "de": "Bitte beide Dokumente hochladen."},
    "open_btn": {"en": "Add this client", "fr": "Ajouter ce client", "de": "Diesen Kunden hinzufügen"},
    "k_cash_help": {"en": "Current account + savings accounts + cash inside accounts.",
                    "fr": "Compte courant + livrets + liquidités dans les comptes.",
                    "de": "Girokonto + Sparkonten + Bargeld in den Konten."},
    "no_stock": {"en": "No single stocks.", "fr": "Pas d'actions en direct.", "de": "Keine Einzelaktien."},
    "rules_t": {"en": "The 8 rules", "fr": "Les 8 règles", "de": "Die 8 Regeln"},
    "r_flag": {"en": "Flag", "fr": "Alerte", "de": "Hinweis"},
    "r_when": {"en": "Fires when", "fr": "Se déclenche si", "de": "Wird ausgelöst, wenn"},
    "r_based": {"en": "Based on", "fr": "Fondé sur", "de": "Grundlage"},
    "not_shown": {"en": "Rules not triggered for this client are not shown. All 8 rules are listed in How it works.",
                  "fr": "Les règles non déclenchées ne sont pas affichées. Les 8 règles sont listées dans Fonctionnement.",
                  "de": "Nicht ausgelöste Regeln werden nicht angezeigt. Alle 8 Regeln stehen unter So funktioniert es."},
    "from": {"en": "From (€)", "fr": "De (€)", "de": "Von (€)"},
    "to": {"en": "Up to (€)", "fr": "Jusqu'à (€)", "de": "Bis (€)"},
    "above": {"en": "and above", "fr": "et au-delà", "de": "und darüber"},
    "rate": {"en": "Rate", "fr": "Taux", "de": "Satz"},
    "status": {"en": "Status", "fr": "Statut", "de": "Status"},
    "points": {"en": "Points", "fr": "Points", "de": "Punkte"},
    "country_col": {"en": "Country", "fr": "Pays", "de": "Land"},
    "foreign_country": {"en": "Country of the foreign income (code, e.g. LU)", "fr": "Pays des revenus étrangers (code, ex. LU)",
                        "de": "Land der ausländischen Einkünfte (Code, z. B. LU)"},
    "slice": {"en": "Part", "fr": "Part", "de": "Teil"},
})

SITUATIONS = {
    "marie_pacse": {"en": "Married / PACS", "fr": "Marié(e) / pacsé(e)", "de": "Verheiratet / PACS"},
    "celibataire": {"en": "Single", "fr": "Célibataire", "de": "Ledig"},
    "divorce": {"en": "Divorced", "fr": "Divorcé(e)", "de": "Geschieden"},
    "veuf": {"en": "Widowed", "fr": "Veuf / veuve", "de": "Verwitwet"},
}

# Boxes of the tax notice that the "Type the numbers" form asks for
AVIS_FIELDS = {
    "salaires": {"en": "Salaries declared in France", "fr": "Salaires déclarés en France", "de": "In Frankreich erklärte Löhne"},
    "revenus_source_etrangere": {"en": "Foreign income (e.g. Luxembourg salary)", "fr": "Revenus de source étrangère (ex. salaire luxembourgeois)",
                                 "de": "Ausländische Einkünfte (z. B. Lohn aus Luxemburg)"},
    "pensions_retraites": {"en": "Pensions", "fr": "Pensions et retraites", "de": "Renten und Pensionen"},
    "revenus_capitaux_mobiliers": {"en": "Dividends and interest", "fr": "Revenus de capitaux mobiliers", "de": "Dividenden und Zinsen"},
    "plus_values_mobilieres": {"en": "Capital gains on shares", "fr": "Plus-values mobilières", "de": "Kursgewinne"},
    "revenus_fonciers": {"en": "Rental income", "fr": "Revenus fonciers", "de": "Mieteinnahmen"},
    "revenu_brut_global": {"en": "Gross total income", "fr": "Revenu brut global", "de": "Gesamtbetrag der Einkünfte"},
    "charges_deductibles": {"en": "Deductible charges", "fr": "Charges déductibles", "de": "Abziehbare Ausgaben"},
    "revenu_imposable": {"en": "Taxable income", "fr": "Revenu net imposable", "de": "Zu versteuerndes Einkommen"},
    "revenu_fiscal_reference": {"en": "Reference tax income (RFR)", "fr": "Revenu fiscal de référence", "de": "Referenzeinkommen (RFR)"},
    "impot_net": {"en": "Net income tax", "fr": "Impôt sur le revenu net", "de": "Einkommensteuer netto"},
    "prelevements_sociaux": {"en": "Social charges", "fr": "Prélèvements sociaux", "de": "Sozialabgaben"},
    "plafond_per_declarant1": {"en": "PER room, person 1", "fr": "Plafond épargne retraite, déclarant 1", "de": "PER-Spielraum, Person 1"},
    "plafond_per_declarant2": {"en": "PER room, person 2", "fr": "Plafond épargne retraite, déclarant 2", "de": "PER-Spielraum, Person 2"},
}

SAMPLE_LABELS = {
    "mercier": {"en": "Mercier family: cross-border couple (Luxembourg, US citizen)",
                "fr": "Famille Mercier : couple frontalier (Luxembourg, citoyenne américaine)",
                "de": "Familie Mercier: Grenzgängerpaar (Luxemburg, US-Bürgerin)"},
    "durand": {"en": "Durand couple: wealthy retirees, 72 and 70",
               "fr": "Couple Durand : retraités aisés, 72 et 70 ans",
               "de": "Ehepaar Durand: vermögende Rentner, 72 und 70"},
    "martin": {"en": "Léa Martin: young professional working in Geneva",
               "fr": "Léa Martin : jeune active travaillant à Genève",
               "de": "Léa Martin: junge Berufstätige, arbeitet in Genf"},
}

RULES_TABLE = [
    ("per.title", {"en": "Marginal rate ≥ 30% and unused PER room; only under 70",
                   "fr": "Tranche ≥ 30 % et plafond PER disponible ; seulement avant 70 ans",
                   "de": "Grenzsteuersatz ≥ 30 % und ungenutzter PER-Spielraum; nur unter 70"}, "law + policy"),
    ("wrappers.title", {"en": "> €2,000 of dividends, interest and gains at the flat tax",
                        "fr": "> 2 000 € de dividendes, intérêts et plus-values à la flat tax",
                        "de": "> 2.000 € Dividenden, Zinsen und Gewinne zur Pauschalsteuer"}, "law + policy"),
    ("high_income.title", {"en": "RFR > €250k single / €500k couple", "fr": "RFR > 250 k€ seul / 500 k€ couple",
                           "de": "RFR > 250.000 € allein / 500.000 € Paar"}, "law"),
    ("concentration.title", {"en": "One stock > 10% of assets", "fr": "Une action > 10 % du patrimoine",
                             "de": "Eine Aktie > 10 % des Vermögens"}, "policy (UCITS 10%)"),
    ("cash.title", {"en": "Cash > 10% of assets", "fr": "Liquidités > 10 % du patrimoine",
                    "de": "Bargeld > 10 % des Vermögens"}, "policy"),
    ("av70.title_closing", {"en": "Client 60-69 (window closing) or 70+", "fr": "Client de 60-69 ans (fenêtre) ou 70 ans et plus",
                    "de": "Kunde 60-69 (Fenster schließt) oder 70+"}, "law + policy"),
    ("pea.title", {"en": "French resident, shares in a normal account, no PEA",
                   "fr": "Résident français, actions en compte-titres, pas de PEA",
                   "de": "In Frankreich ansässig, Aktien im Depot, kein PEA"}, "law"),
    ("intl.title", {"en": "Citizen of, living in or working in another country",
                    "fr": "Citoyen, résident ou travailleur d'un autre pays",
                    "de": "Bürger, Einwohner oder Arbeitnehmer eines anderen Landes"}, "country table"),
]

# ---------------------------------------------------------------------------
# Simple wording (round 4): short help texts, one word instead of "X / Y"
# ---------------------------------------------------------------------------
UI.update({
    "k_tmi": {"en": "Tax rate", "fr": "Tranche d'impôt", "de": "Steuersatz"},
    "k_tmi_help": {"en": "The tax paid on the last €100 earned. 30% means €30.",
                   "fr": "L'impôt payé sur les 100 derniers euros gagnés. 30 % veut dire 30 €.",
                   "de": "Die Steuer auf die letzten 100 € Einkommen. 30 % heißt 30 €."},
    "k_per": {"en": "PER room left", "fr": "Plafond PER restant", "de": "PER-Spielraum"},
    "k_per_help": {"en": "How much the client can still put in a PER and deduct from tax. Written on the tax notice.",
                   "fr": "Ce que le client peut encore verser sur un PER et déduire de ses impôts. Indiqué sur l'avis d'impôt.",
                   "de": "Wie viel der Kunde noch in einen PER einzahlen und von der Steuer abziehen kann. Steht im Steuerbescheid."},
    "k_cash_help": {"en": "Money not invested: bank account and savings accounts.",
                    "fr": "Argent non investi : compte courant et livrets.",
                    "de": "Nicht angelegtes Geld: Girokonto und Sparkonten."},
    "lives_in": {"en": "Home:", "fr": "Domicile :", "de": "Wohnort:"},
    "works_in": {"en": "Work:", "fr": "Travail :", "de": "Arbeitsort:"},
    "no_work": {"en": "Retired", "fr": "Retraité", "de": "In Rente"},
    "flags_caption": {"en": "Fixed rules, no AI: the same client always gets the same flags. Each flag shows the numbers and the source.",
                      "fr": "Règles fixes, sans IA : le même client a toujours les mêmes alertes. Chaque alerte montre les chiffres et la source.",
                      "de": "Feste Regeln, ohne KI: derselbe Kunde bekommt immer dieselben Hinweise. Jeder Hinweis zeigt Zahlen und Quelle."},
    "checks_caption": {"en": "The AI can misread a number. These checks redo the math of the documents to catch it.",
                       "fr": "L'IA peut mal lire un chiffre. Ces contrôles refont les calculs des documents pour le repérer.",
                       "de": "Die KI kann eine Zahl falsch lesen. Diese Prüfungen rechnen die Dokumente nach, um das zu finden."},
    "sources_caption": {"en": "Every number the tool uses. law = set by law. policy = our own choice. All numbers live in one file: engine/sources.py.",
                        "fr": "Tous les chiffres utilisés. law = fixé par la loi. policy = notre choix. Tous les chiffres sont dans un seul fichier : engine/sources.py.",
                        "de": "Alle verwendeten Zahlen. law = gesetzlich. policy = unsere Wahl. Alle Zahlen stehen in einer Datei: engine/sources.py."},
    "demo_note": {"en": "Public demo: the AI is off, so it is free. Clients you add disappear when you close the tab. Download the client file to keep them.",
                  "fr": "Démo publique : l'IA est coupée, donc c'est gratuit. Les clients ajoutés disparaissent quand vous fermez l'onglet. Téléchargez le fichier client pour les garder.",
                  "de": "Öffentliche Demo: Die KI ist aus, also kostenlos. Hinzugefügte Kunden verschwinden beim Schließen des Tabs. Kundendatei herunterladen, um sie zu behalten."},
    "ai_locked": {"en": "Reading PDFs needs the AI, which is off on the public demo because it costs money. Use 'Type the numbers' instead: it is free.",
                  "fr": "Lire des PDF demande l'IA, coupée sur la démo publique car elle coûte de l'argent. Utilisez plutôt « Saisir les chiffres » : c'est gratuit.",
                  "de": "PDFs lesen braucht die KI, die in der Demo aus ist, weil sie Geld kostet. Nutzen Sie „Zahlen eintippen“: das ist kostenlos."},
    "upload_stmt": {"en": "Bank statement, PDF", "fr": "Relevé bancaire, PDF", "de": "Kontoauszug, PDF"},
    "col_work": {"en": "Works in (empty if retired)", "fr": "Travaille en (vide si retraité)", "de": "Arbeitet in (leer bei Rente)"},
})
SITUATIONS["marie_pacse"] = {"en": "Married", "fr": "Marié", "de": "Verheiratet"}
SITUATIONS["veuf"] = {"en": "Widowed", "fr": "Veuf", "de": "Verwitwet"}
SITUATIONS["divorce"] = {"en": "Divorced", "fr": "Divorcé", "de": "Geschieden"}
CLASS_LABELS["fund"] = {"en": "Funds (ETFs)", "fr": "Fonds (ETF)", "de": "Fonds (ETFs)"}
RULES_TABLE[2] = ("high_income.title", {"en": "Income above €250k (single) or €500k (couple)",
                                        "fr": "Revenu au-dessus de 250 000 € (seul) ou 500 000 € (couple)",
                                        "de": "Einkommen über 250.000 € (allein) oder 500.000 € (Paar)"}, "law")

# ---------------------------------------------------------------------------
# Round 4: portfolio, simulations, compare, update documents
# ---------------------------------------------------------------------------
UI.update({
    "col_sector": {"en": "Industry", "fr": "Secteur", "de": "Branche"},
    "col_market": {"en": "Market", "fr": "Marché", "de": "Markt"},
    "col_exchange": {"en": "Stock exchange", "fr": "Bourse", "de": "Börse"},
    "col_weight": {"en": "% of assets", "fr": "% du patrimoine", "de": "% des Vermögens"},
    "col_gain": {"en": "Gain €", "fr": "Plus-value €", "de": "Gewinn €"},
    "col_gain_pct": {"en": "Gain %", "fr": "Plus-value %", "de": "Gewinn %"},
    "t_portfolio": {"en": "💼 Portfolio", "fr": "💼 Portefeuille", "de": "💼 Portfolio"},
    "t_sim": {"en": "🧪 Simulations", "fr": "🧪 Simulations", "de": "🧪 Simulationen"},
    "pf_caption": {"en": "Every investment, with its industry, its market and its stock exchange. Cash is not in this table.",
                   "fr": "Chaque placement, avec son secteur, son marché et sa bourse. Les liquidités ne sont pas dans ce tableau.",
                   "de": "Jede Anlage mit Branche, Markt und Börse. Bargeld ist nicht in dieser Tabelle."},
    "pf_how": {"en": "How we know: the ISIN code (the ID card of a security) is looked up in a small table. FR... = France, US... = United States. Unknown means: to complete by hand.",
               "fr": "Comment on le sait : le code ISIN (la carte d'identité d'un titre) est cherché dans une petite table. FR... = France, US... = États-Unis. Inconnu veut dire : à compléter à la main.",
               "de": "Woher wir das wissen: Der ISIN-Code (der Ausweis eines Wertpapiers) wird in einer kleinen Tabelle gesucht. FR... = Frankreich, US... = USA. Unbekannt heißt: von Hand ergänzen."},
    "chart_sector": {"en": "Investments by industry", "fr": "Placements par secteur", "de": "Anlagen nach Branche"},
    "chart_market": {"en": "Investments by market", "fr": "Placements par marché", "de": "Anlagen nach Markt"},
    "invested": {"en": "Invested", "fr": "Investi", "de": "Investiert"},
    "no_positions": {"en": "No investments yet: only cash.", "fr": "Pas encore de placements : seulement des liquidités.",
                     "de": "Noch keine Anlagen: nur Bargeld."},
    # simulations
    "sim_intro": {"en": "Try ideas before the meeting. Nothing here changes the client file. Simplified tax math: good for an order of size, not for a tax return.",
                  "fr": "Testez des idées avant le rendez-vous. Rien ici ne modifie le dossier client. Calcul d'impôt simplifié : bon pour un ordre de grandeur, pas pour une déclaration.",
                  "de": "Ideen vor dem Termin testen. Nichts hier ändert die Kundendatei. Vereinfachte Steuerrechnung: gut für eine Größenordnung, nicht für eine Steuererklärung."},
    "sim_per_t": {"en": "1. Pay money into a PER", "fr": "1. Verser sur un PER", "de": "1. In einen PER einzahlen"},
    "sim_per_amount": {"en": "Amount paid in this year", "fr": "Montant versé cette année", "de": "Einzahlung dieses Jahr"},
    "sim_tax_before": {"en": "Tax before", "fr": "Impôt avant", "de": "Steuer vorher"},
    "sim_tax_after": {"en": "Tax after", "fr": "Impôt après", "de": "Steuer nachher"},
    "sim_saving": {"en": "Tax saved", "fr": "Impôt économisé", "de": "Gesparte Steuer"},
    "sim_real_cost": {"en": "Real cost of the payment", "fr": "Coût réel du versement", "de": "Echte Kosten der Einzahlung"},
    "sim_per_none": {"en": "Nobody in this household can deduct PER payments (age 70 or more), or there is no PER room left.",
                     "fr": "Personne dans ce foyer ne peut déduire de versement PER (70 ans ou plus), ou il ne reste plus de plafond.",
                     "de": "Niemand in diesem Haushalt kann PER-Einzahlungen abziehen (70 oder älter), oder es gibt keinen Spielraum mehr."},
    "sim_foreign": {"en": "Part of the income comes from abroad: the real saving is smaller than shown.",
                    "fr": "Une partie des revenus vient de l'étranger : l'économie réelle est plus petite qu'affiché.",
                    "de": "Ein Teil des Einkommens kommt aus dem Ausland: die echte Ersparnis ist kleiner als angezeigt."},
    "sim_flat_t": {"en": "2. Investment income: flat tax or tax scale?", "fr": "2. Revenus financiers : flat tax ou barème ?",
                   "de": "2. Kapitalerträge: Pauschalsteuer oder Tarif?"},
    "sim_flat_help": {"en": "By default, dividends, interest and gains pay the flat tax (31.4%). The client can choose the normal tax scale instead. It is one choice for all of this income, each year.",
                      "fr": "Par défaut, dividendes, intérêts et plus-values paient la flat tax (31,4 %). Le client peut choisir le barème à la place. C'est un seul choix pour tous ces revenus, chaque année.",
                      "de": "Standardmäßig zahlen Dividenden, Zinsen und Gewinne die Pauschalsteuer (31,4 %). Der Kunde kann stattdessen den normalen Tarif wählen. Das ist eine Wahl für alle diese Erträge, jedes Jahr."},
    "dividends": {"en": "Dividends", "fr": "Dividendes", "de": "Dividenden"},
    "interest": {"en": "Interest", "fr": "Intérêts", "de": "Zinsen"},
    "gains": {"en": "Gains on sales", "fr": "Plus-values", "de": "Veräußerungsgewinne"},
    "flat_tax": {"en": "Flat tax", "fr": "Flat tax", "de": "Pauschalsteuer"},
    "scale": {"en": "Tax scale", "fr": "Barème", "de": "Tarif"},
    "income_tax": {"en": "Income tax", "fr": "Impôt sur le revenu", "de": "Einkommensteuer"},
    "social": {"en": "Social charges (18.6%)", "fr": "Prélèvements sociaux (18,6 %)", "de": "Sozialabgaben (18,6 %)"},
    "csg_back": {"en": "Saved next year (6.8% deductible)", "fr": "Économie l'an prochain (6,8 % déductible)",
                 "de": "Ersparnis im Folgejahr (6,8 % abziehbar)"},
    "total_cost": {"en": "Total cost", "fr": "Coût total", "de": "Gesamtkosten"},
    "best_flat": {"en": "✅ The flat tax is cheaper by {d}.", "fr": "✅ La flat tax est moins chère de {d}.",
                  "de": "✅ Die Pauschalsteuer ist um {d} günstiger."},
    "best_scale": {"en": "✅ The tax scale is cheaper by {d}. Worth discussing.", "fr": "✅ Le barème est moins cher de {d}. À discuter.",
                   "de": "✅ Der Tarif ist um {d} günstiger. Besprechen."},
    "rule_thumb": {"en": "Simple rule: the tax scale is often better when the tax rate is 0% or 11%. From 30%, the flat tax usually wins.",
                   "fr": "Règle simple : le barème est souvent meilleur quand la tranche est à 0 % ou 11 %. À partir de 30 %, la flat tax gagne en général.",
                   "de": "Einfache Regel: Der Tarif ist oft besser bei 0 % oder 11 % Steuersatz. Ab 30 % gewinnt meist die Pauschalsteuer."},
    "sim_pf_t": {"en": "3. Change the portfolio", "fr": "3. Modifier le portefeuille", "de": "3. Portfolio ändern"},
    "sim_invest": {"en": "Invest this cash", "fr": "Investir ces liquidités", "de": "Dieses Bargeld anlegen"},
    "sim_target": {"en": "Into", "fr": "Sur", "de": "In"},
    "sim_sell": {"en": "Sell this part of the biggest share ({name})", "fr": "Vendre cette part de la plus grosse action ({name})",
                 "de": "Diesen Teil der größten Aktie verkaufen ({name})"},
    "sim_sale_tax": {"en": "Tax on the sale", "fr": "Impôt sur la vente", "de": "Steuer auf den Verkauf"},
    "before": {"en": "Before", "fr": "Avant", "de": "Vorher"},
    "after": {"en": "After", "fr": "Après", "de": "Nachher"},
    "flags_after": {"en": "Flags after the change", "fr": "Alertes après le changement", "de": "Hinweise nach der Änderung"},
    "flag_gone": {"en": "disappears", "fr": "disparaît", "de": "verschwindet"},
    "flag_stays": {"en": "stays", "fr": "reste", "de": "bleibt"},
    "flag_new": {"en": "new", "fr": "nouvelle", "de": "neu"},
    # compare
    "compare": {"en": "📊 Compare clients", "fr": "📊 Comparer les clients", "de": "📊 Kunden vergleichen"},
    "compare_caption": {"en": "All clients side by side. Click a column title to sort.",
                        "fr": "Tous les clients côte à côte. Cliquez sur un titre de colonne pour trier.",
                        "de": "Alle Kunden nebeneinander. Auf einen Spaltentitel klicken zum Sortieren."},
    "client": {"en": "Client", "fr": "Client", "de": "Kunde"},
    "n_flags": {"en": "Flags", "fr": "Alertes", "de": "Hinweise"},
    "n_high": {"en": "Urgent flags", "fr": "Alertes urgentes", "de": "Dringende Hinweise"},
    "equity_share": {"en": "Shares and funds", "fr": "Actions et fonds", "de": "Aktien und Fonds"},
    "compare_mix": {"en": "What each client owns", "fr": "Ce que possède chaque client", "de": "Was jeder Kunde besitzt"},
    # update documents
    "update_t": {"en": "Update this client's documents", "fr": "Mettre à jour les documents du client",
                 "de": "Dokumente dieses Kunden aktualisieren"},
    "update_help": {"en": "A new tax notice or a new bank statement? Replace it here. The client form, flags and brief update at once.",
                    "fr": "Un nouvel avis d'impôt ou un nouveau relevé ? Remplacez-le ici. La fiche, les alertes et la note se mettent à jour tout de suite.",
                    "de": "Neuer Steuerbescheid oder neuer Kontoauszug? Hier ersetzen. Formular, Hinweise und Notiz werden sofort aktualisiert."},
    "upd_avis": {"en": "📄 New tax notice", "fr": "📄 Nouvel avis d'impôt", "de": "📄 Neuer Steuerbescheid"},
    "upd_stmt": {"en": "🏦 New bank statement", "fr": "🏦 Nouveau relevé bancaire", "de": "🏦 Neuer Kontoauszug"},
    "upd_pdf": {"en": "Upload the PDF (AI)", "fr": "Importer le PDF (IA)", "de": "PDF hochladen (KI)"},
    "upd_type": {"en": "Or change the numbers (free):", "fr": "Ou modifier les chiffres (gratuit) :",
                 "de": "Oder die Zahlen ändern (kostenlos):"},
    "upd_save": {"en": "Save the changes", "fr": "Enregistrer les changements", "de": "Änderungen speichern"},
    "upd_done": {"en": "Updated.", "fr": "Mis à jour.", "de": "Aktualisiert."},
})

# ---------------------------------------------------------------------------
# Round 5: home page, navigation, design
# ---------------------------------------------------------------------------
UI.update({
    "nav_home": {"en": "🏠 Home", "fr": "🏠 Accueil", "de": "🏠 Start"},
    "nav_about": {"en": "How it works", "fr": "Comment ça marche", "de": "So funktioniert es"},
    "home_kicker": {"en": "Private banking · France & Luxembourg", "fr": "Banque privée · France & Luxembourg",
                    "de": "Private Banking · Frankreich & Luxemburg"},
    "home_title": {"en": "Prepare a first client meeting in one minute",
                   "fr": "Préparez un premier rendez-vous client en une minute",
                   "de": "Ein Erstgespräch in einer Minute vorbereiten"},
    "home_sub": {"en": "Give the tax notice and the bank statement. The tool reads them, checks the numbers, finds the topics to discuss and writes a one-page note.",
                 "fr": "Donnez l'avis d'impôt et le relevé bancaire. L'outil les lit, vérifie les chiffres, trouve les sujets à aborder et rédige une note d'une page.",
                 "de": "Steuerbescheid und Kontoauszug geben. Das Tool liest sie, prüft die Zahlen, findet die Gesprächsthemen und schreibt eine einseitige Notiz."},
    "pill1": {"en": "⏱ 1 minute instead of 3 hours", "fr": "⏱ 1 minute au lieu de 3 heures", "de": "⏱ 1 Minute statt 3 Stunden"},
    "pill2": {"en": "📚 A source for every number", "fr": "📚 Une source pour chaque chiffre", "de": "📚 Eine Quelle für jede Zahl"},
    "pill3": {"en": "🛡 Fixed rules, AI only reads and writes", "fr": "🛡 Règles fixes, l'IA ne fait que lire et écrire",
              "de": "🛡 Feste Regeln, KI liest und schreibt nur"},
    "home_pick": {"en": "Choose a client", "fr": "Choisissez un client", "de": "Kunden wählen"},
    "open": {"en": "Open", "fr": "Ouvrir", "de": "Öffnen"},
    "new_card": {"en": "Your own client: type the numbers or open a saved file.",
                 "fr": "Votre propre client : saisissez les chiffres ou ouvrez un fichier.",
                 "de": "Eigener Kunde: Zahlen eintippen oder Datei öffnen."},
    "home_steps": {"en": "How it works", "fr": "Comment ça marche", "de": "So funktioniert es"},
    "n_flags_txt": {"en": "{n} topics to discuss", "fr": "{n} sujets à aborder", "de": "{n} Gesprächsthemen"},
    "edit_profile": {"en": "✏️ Edit profile", "fr": "✏️ Modifier le profil", "de": "✏️ Profil bearbeiten"},
    "t_file": {"en": "🗂️ File", "fr": "🗂️ Dossier", "de": "🗂️ Akte"},
    "t_docs": {"en": "Documents", "fr": "Documents", "de": "Dokumente"},
    "t_update": {"en": "Update", "fr": "Mettre à jour", "de": "Aktualisieren"},
    "about_title": {"en": "How it works", "fr": "Comment ça marche", "de": "So funktioniert es"},
    "kpi_assets_sub": {"en": "All accounts together", "fr": "Tous les comptes", "de": "Alle Konten zusammen"},
    "kpi_income_sub": {"en": "From the tax notice", "fr": "Selon l'avis d'impôt", "de": "Laut Steuerbescheid"},
    "kpi_tmi_sub": {"en": "Tax on the last €100 earned", "fr": "Impôt sur les 100 derniers euros", "de": "Steuer auf die letzten 100 €"},
    "kpi_per_sub": {"en": "Can still be deducted", "fr": "Encore déductible", "de": "Noch abziehbar"},
    "kpi_cash_sub": {"en": "Money not invested", "fr": "Argent non investi", "de": "Nicht angelegtes Geld"},
    "kpi_stock_sub": {"en": "Biggest single share", "fr": "Plus grosse action seule", "de": "Größte Einzelaktie"},
    "urgent": {"en": "urgent", "fr": "urgent", "de": "dringend"},
})

# ---------------------------------------------------------------------------
# Round 6: a calmer, more "private bank" look. No emoji in the interface texts.
# ---------------------------------------------------------------------------
UI.update({
    "client_no": {"en": "Client no.", "fr": "N° client", "de": "Kunden-Nr."},
    "home_kicker": {"en": "Client onboarding · France and Luxembourg", "fr": "Entrée en relation · France et Luxembourg",
                    "de": "Kundenaufnahme · Frankreich und Luxemburg"},
    "pill1": {"en": "One minute instead of three hours", "fr": "Une minute au lieu de trois heures",
              "de": "Eine Minute statt drei Stunden"},
    "pill2": {"en": "A source for every number", "fr": "Une source pour chaque chiffre", "de": "Eine Quelle für jede Zahl"},
    "pill3": {"en": "Fixed rules decide, the AI only reads and writes", "fr": "Des règles fixes décident, l'IA ne fait que lire et écrire",
              "de": "Feste Regeln entscheiden, die KI liest und schreibt nur"},
})


def _no_emoji(text: str) -> str:
    """Remove a leading emoji or symbol ("🏠 Home" -> "Home")."""
    i = 0
    while i < len(text) and not (text[i].isalnum() or text[i] in "«(\"'{€"):
        i += 1
    return text[i:]


for _entry in UI.values():
    for _k, _v in _entry.items():
        _entry[_k] = _no_emoji(_v)

# ---------------------------------------------------------------------------
# Round 7: friendlier home page
# ---------------------------------------------------------------------------
HOME_TITLE = {"en": "Your next client meeting, ready in <em>one minute</em>",
              "fr": "Votre prochain rendez-vous client, prêt en <em>une minute</em>",
              "de": "Ihr nächstes Kundengespräch, fertig in <em>einer Minute</em>"}
FACTS = {"en": ["<b>1 min</b> instead of 3 hours", "<b>100%</b> of numbers sourced", "<b>3</b> languages"],
         "fr": ["<b>1 min</b> au lieu de 3 heures", "<b>100 %</b> des chiffres sourcés", "<b>3</b> langues"],
         "de": ["<b>1 Min.</b> statt 3 Stunden", "<b>100 %</b> der Zahlen mit Quelle", "<b>3</b> Sprachen"]}
ILLU = {"en": ("Tax notice", "Bank statement", "Meeting note"),
        "fr": ("Avis d'impôt", "Relevé bancaire", "Note de RDV"),
        "de": ("Steuerbescheid", "Kontoauszug", "Gesprächsnotiz")}
UI.update({
    "home_kicker": {"en": "For private bankers in France and Luxembourg", "fr": "Pour les banquiers privés en France et au Luxembourg",
                    "de": "Für Private Banker in Frankreich und Luxemburg"},
})

# ---------------------------------------------------------------------------
# Round 8: calm, clean home page
# ---------------------------------------------------------------------------
UI.update({
    "home_hello": {"en": "Your clients", "fr": "Vos clients", "de": "Ihre Kunden"},
    "home_hint": {"en": "Open a client to prepare the meeting.", "fr": "Ouvrez un client pour préparer le rendez-vous.",
                  "de": "Kunden öffnen, um das Gespräch vorzubereiten."},
})

# ---------------------------------------------------------------------------
# News tab
# ---------------------------------------------------------------------------
UI.update({
    "t_news": {"en": "News", "fr": "Actualités", "de": "Nachrichten"},
    "news_intro": {"en": "Only the news that concern this client, and why. Trusted sources only, checked on {d}.",
                   "fr": "Seulement les actualités qui concernent ce client, et pourquoi. Sources sûres uniquement, vérifiées le {d}.",
                   "de": "Nur Nachrichten, die diesen Kunden betreffen, und warum. Nur sichere Quellen, geprüft am {d}."},
    "news_all": {"en": "All", "fr": "Tout", "de": "Alle"},
    "news_why": {"en": "Why this client", "fr": "Pourquoi ce client", "de": "Warum dieser Kunde"},
    "news_none": {"en": "No news for this client right now.", "fr": "Aucune actualité pour ce client en ce moment.",
                  "de": "Im Moment keine Nachrichten für diesen Kunden."},
    "news_rule": {"en": "The app never says buy or sell: advice on a precise security is regulated (MiFID II). It shows what to discuss, the banker decides.",
                  "fr": "L'app ne dit jamais acheter ou vendre : le conseil sur un titre précis est réglementé (MiFID II). Elle montre quoi aborder, le banquier décide.",
                  "de": "Die App sagt nie kaufen oder verkaufen: Beratung zu einem Wertpapier ist reguliert (MiFID II). Sie zeigt Gesprächsthemen, der Banker entscheidet."},
    "home_news": {"en": "This week's news for your clients", "fr": "L'actualité de la semaine pour vos clients",
                  "de": "Nachrichten der Woche für Ihre Kunden"},
    "news_clients": {"en": "Concerns", "fr": "Concerne", "de": "Betrifft"},
    "news_nobody": {"en": "No client concerned", "fr": "Aucun client concerné", "de": "Kein Kunde betroffen"},
})

# ---------------------------------------------------------------------------
# Live prices and yearly income
# ---------------------------------------------------------------------------
UI.update({
    "live_toggle": {"en": "Live prices", "fr": "Cours en direct", "de": "Live-Kurse"},
    "live_help": {"en": "Share values = number of shares x price from Yahoo Finance, refreshed every 15 minutes. Funds keep the statement value.",
                  "fr": "Valeur des actions = nombre de titres x cours Yahoo Finance, mis à jour toutes les 15 minutes. Les fonds gardent la valeur du relevé.",
                  "de": "Aktienwert = Stückzahl x Kurs von Yahoo Finance, alle 15 Minuten aktualisiert. Fonds behalten den Wert des Auszugs."},
    "live_ok": {"en": "Live prices at {t} (Yahoo Finance, can be 15 min late). Funds keep the statement value.",
                "fr": "Cours en direct à {t} (Yahoo Finance, jusqu'à 15 min de retard). Les fonds gardent la valeur du relevé.",
                "de": "Live-Kurse um {t} (Yahoo Finance, bis 15 Min. verzögert). Fonds behalten den Wert des Auszugs."},
    "live_fake": {"en": "FAKE test prices (offline test mode).", "fr": "Cours FICTIFS de test (mode hors connexion).",
                  "de": "FIKTIVE Testkurse (Offline-Testmodus)."},
    "live_none": {"en": "Live prices not available right now: values of the bank statement.",
                  "fr": "Cours en direct indisponibles pour le moment : valeurs du relevé bancaire.",
                  "de": "Live-Kurse gerade nicht verfügbar: Werte des Kontoauszugs."},
    "live_off": {"en": "Values of the bank statement.", "fr": "Valeurs du relevé bancaire.", "de": "Werte des Kontoauszugs."},
    "col_qty": {"en": "Shares", "fr": "Nb de titres", "de": "Stück"},
    "col_price": {"en": "Price €", "fr": "Cours €", "de": "Kurs €"},
    "col_div": {"en": "Dividend 12 months (€ per share)", "fr": "Dividende 12 mois (€ par titre)", "de": "Dividende 12 Monate (€ je Aktie)"},
    "col_income": {"en": "Yearly income €", "fr": "Revenu annuel €", "de": "Jahresertrag €"},
    "col_splits": {"en": "Splits (5 years)", "fr": "Splits (5 ans)", "de": "Splits (5 Jahre)"},
    "k_income_year": {"en": "Estimated yearly income", "fr": "Revenu annuel estimé", "de": "Geschätzter Jahresertrag"},
    "k_income_year_sub": {"en": "Dividends and interest", "fr": "Dividendes et intérêts", "de": "Dividenden und Zinsen"},
    "inc_title": {"en": "Estimated yearly income", "fr": "Revenu annuel estimé", "de": "Geschätzter Jahresertrag"},
    "inc_div": {"en": "Share dividends (last 12 months)", "fr": "Dividendes des actions (12 derniers mois)", "de": "Aktiendividenden (letzte 12 Monate)"},
    "inc_liv": {"en": "Livret interest ({r})", "fr": "Intérêts des livrets ({r})", "de": "Sparbuchzinsen ({r})"},
    "inc_fe": {"en": "Fonds euros ({r}, 2025 average)", "fr": "Fonds euros ({r}, moyenne 2025)", "de": "Fonds euros ({r}, Schnitt 2025)"},
    "inc_total": {"en": "Total before tax", "fr": "Total avant impôt", "de": "Summe vor Steuern"},
    "inc_unknown": {"en": "No dividend data for: {n}.", "fr": "Pas de données de dividende pour : {n}.", "de": "Keine Dividendendaten für: {n}."},
    "inc_note": {"en": "Funds and bonds are not counted: many funds keep their income inside (capitalisation).",
                 "fr": "Les fonds et obligations ne sont pas comptés : beaucoup de fonds gardent leurs revenus (capitalisation).",
                 "de": "Fonds und Anleihen zählen nicht mit: viele Fonds behalten ihre Erträge (thesaurierend)."},
    "no_splits": {"en": "none", "fr": "aucun", "de": "keine"},
    "splits_note": {"en": "A split gives more shares at a lower price: the value held does not change.",
                    "fr": "Un split donne plus d'actions à un prix plus bas : la valeur détenue ne change pas.",
                    "de": "Ein Split gibt mehr Aktien zu einem niedrigeren Preis: der gehaltene Wert ändert sich nicht."},
})
UI.update({
    "news_live": {"en": "Live: latest news", "fr": "En direct : dernières infos", "de": "Live: neueste Nachrichten"},
    "news_live_help": {"en": "Refreshed every hour. News on the client's shares from big news agencies and financial papers only, and the official feeds of the AMF and the ECB.",
                       "fr": "Mis à jour toutes les heures. Infos sur les actions du client venant uniquement des grandes agences et journaux financiers, et flux officiels de l'AMF et de la BCE.",
                       "de": "Stündlich aktualisiert. Nachrichten zu den Aktien des Kunden nur von großen Agenturen und Finanzzeitungen, dazu die offiziellen Feeds von AMF und EZB."},
    "news_live_none": {"en": "Live news not available right now.", "fr": "Infos en direct indisponibles pour le moment.",
                       "de": "Live-Nachrichten gerade nicht verfügbar."},
    "news_official": {"en": "Official", "fr": "Officiel", "de": "Offiziell"},
})
UI.update({
    "sim_pf_t": {"en": "3. Buy and sell", "fr": "3. Acheter et vendre", "de": "3. Kaufen und verkaufen"},
    "buy_help": {"en": "Search any listed share or fund, see its price over one year, add it to a basket. The money comes from the client's cash.",
                 "fr": "Cherchez n'importe quelle action ou fonds coté, voyez son cours sur un an, ajoutez-le au panier. L'argent vient des liquidités du client.",
                 "de": "Beliebige Aktie oder Fonds suchen, Kurs über ein Jahr sehen, in den Korb legen. Das Geld kommt aus der Liquidität des Kunden."},
    "buy_search": {"en": "Search a share or a fund", "fr": "Chercher une action ou un fonds", "de": "Aktie oder Fonds suchen"},
    "buy_search_ph": {"en": "Name or ticker: Apple, Nvidia, LVMH, Costco...", "fr": "Nom ou code : Apple, Nvidia, LVMH, Costco...",
                      "de": "Name oder Kürzel: Apple, Nvidia, LVMH, Costco..."},
    "buy_no_result": {"en": "Nothing found (or search not available right now).", "fr": "Rien trouvé (ou recherche indisponible pour le moment).",
                      "de": "Nichts gefunden (oder Suche gerade nicht verfügbar)."},
    "buy_pick": {"en": "Results", "fr": "Résultats", "de": "Ergebnisse"},
    "buy_no_price": {"en": "No price for this one right now.", "fr": "Pas de cours pour celui-ci pour le moment.",
                     "de": "Gerade kein Kurs dafür."},
    "buy_chart_cap": {"en": "Price over one year: {c}. Source: Yahoo Finance.", "fr": "Cours sur un an : {c}. Source : Yahoo Finance.",
                      "de": "Kurs über ein Jahr: {c}. Quelle: Yahoo Finance."},
    "buy_amount": {"en": "Amount to invest (€)", "fr": "Montant à investir (€)", "de": "Anlagebetrag (€)"},
    "buy_shares": {"en": "About {n} shares.", "fr": "Environ {n} titres.", "de": "Etwa {n} Stück."},
    "buy_add": {"en": "Add to basket", "fr": "Ajouter au panier", "de": "In den Korb"},
    "buy_basket": {"en": "Basket", "fr": "Panier", "de": "Korb"},
    "buy_clear": {"en": "Empty the basket", "fr": "Vider le panier", "de": "Korb leeren"},
    "buy_perf": {"en": "One year of each line (base 100)", "fr": "Un an de chaque ligne (base 100)", "de": "Ein Jahr je Position (Basis 100)"},
    "buy_base100": {"en": "Base 100", "fr": "Base 100", "de": "Basis 100"},
    "past_perf": {"en": "Past performance does not predict future performance.", "fr": "Les performances passées ne préjugent pas des performances futures.",
                  "de": "Vergangene Wertentwicklung ist kein Hinweis auf künftige."},
    "buy_missing": {"en": "Not enough cash: {m} could not be invested.", "fr": "Pas assez de liquidités : {m} n'ont pas pu être investis.",
                    "de": "Nicht genug Liquidität: {m} konnten nicht angelegt werden."},
})
UI.update({
    "deck_btn": {"en": "Presentation", "fr": "Présentation", "de": "Präsentation"},
    "deck_help": {"en": "The client's situation in 7 pages, ready to show: PowerPoint (editable) or PDF.",
                  "fr": "La situation du client en 7 pages, prête à montrer : PowerPoint (modifiable) ou PDF.",
                  "de": "Die Lage des Kunden auf 7 Seiten, bereit zum Zeigen: PowerPoint (bearbeitbar) oder PDF."},
    "deck_make": {"en": "Create the presentation", "fr": "Créer la présentation", "de": "Präsentation erstellen"},
    "deck_cover_kicker": {"en": "Wealth review", "fr": "Point patrimonial", "de": "Vermögensübersicht"},
    "deck_client_no": {"en": "Client no.", "fr": "N° client", "de": "Kunden-Nr."},
    "deck_kpis": {"en": "Key numbers", "fr": "Les chiffres clés", "de": "Die wichtigsten Zahlen"},
    "deck_glance": {"en": "At a glance", "fr": "En bref", "de": "Auf einen Blick"},
    "deck_glance_note": {"en": "{n} topics for the meeting, {h} of them a priority.",
                         "fr": "{n} sujets pour le rendez-vous, dont {h} prioritaires.",
                         "de": "{n} Themen für das Gespräch, davon {h} vorrangig."},
    "deck_top": {"en": "The main investments", "fr": "Les principaux placements", "de": "Die wichtigsten Anlagen"},
    "deck_topics3": {"en": "Three topics for the meeting", "fr": "Trois sujets pour le rendez-vous", "de": "Drei Themen für das Gespräch"},
    "deck_split": {"en": "Where the money is", "fr": "Où est l'argent", "de": "Wo das Geld liegt"},
    "deck_positions": {"en": "The investments", "fr": "Les placements", "de": "Die Anlagen"},
    "deck_topics": {"en": "Topics to discuss", "fr": "Les sujets à aborder", "de": "Gesprächsthemen"},
    "deck_news": {"en": "News that concern you", "fr": "L'actualité qui vous concerne", "de": "Nachrichten, die Sie betreffen"},
    "deck_sources": {"en": "Good to know", "fr": "À savoir", "de": "Gut zu wissen"},
    "deck_src1": {"en": "Figures: the client's tax notice and bank statement; share prices from Yahoo Finance when live.",
                  "fr": "Chiffres : avis d'impôt et relevé bancaire du client ; cours Yahoo Finance quand ils sont en direct.",
                  "de": "Zahlen: Steuerbescheid und Kontoauszug des Kunden; Kurse von Yahoo Finance, wenn live."},
    "deck_src2": {"en": "Tax rules and rates: each number has a source in the app (engine/sources.py).",
                  "fr": "Règles et taux fiscaux : chaque chiffre a sa source dans l'app (engine/sources.py).",
                  "de": "Steuerregeln und Sätze: jede Zahl hat ihre Quelle in der App (engine/sources.py)."},
    "deck_src3": {"en": "Tax amounts are estimates, not a tax return. Fake data: demo only.",
                  "fr": "Les montants d'impôt sont des estimations, pas une déclaration. Données fictives : démonstration.",
                  "de": "Steuerbeträge sind Schätzungen, keine Erklärung. Fiktive Daten: nur Demo."},
})

# ---- Manual entry of a share, life and family, giving ----
UI.update({
    "man_t": {"en": "Share not found? Type it by hand", "fr": "Action introuvable ? La saisir à la main",
              "de": "Aktie nicht gefunden? Von Hand eingeben"},
    "man_help": {"en": "The search uses Yahoo Finance. Some markets are not in it (for example Lagos for Dangote Cement). "
                       "Type the name and price you see on Google Finance or Investing.com.",
                 "fr": "La recherche utilise Yahoo Finance. Certaines Bourses n'y sont pas (par exemple Lagos pour Dangote Cement). "
                       "Tapez le nom et le cours que vous voyez sur Google Finance ou Investing.com.",
                 "de": "Die Suche nutzt Yahoo Finance. Manche Börsen fehlen dort (zum Beispiel Lagos für Dangote Cement). "
                       "Geben Sie Namen und Kurs ein, die Sie bei Google Finance oder Investing.com sehen."},
    "man_follow": {"en": "Check the price on:", "fr": "Voir le cours sur :", "de": "Kurs ansehen auf:"},
    "man_name": {"en": "Name", "fr": "Nom", "de": "Name"},
    "man_cur": {"en": "Currency", "fr": "Devise", "de": "Währung"},
    "man_other": {"en": "Other", "fr": "Autre", "de": "Andere"},
    "man_price": {"en": "Price of one share", "fr": "Cours d'une action", "de": "Kurs einer Aktie"},
    "man_rate": {"en": "Value of 1 {c} in €", "fr": "Valeur de 1 {c} en €", "de": "Wert von 1 {c} in €"},
    "man_eur": {"en": "One share = {p}. That is about {n} shares.", "fr": "Une action = {p}. Soit environ {n} actions.",
                "de": "Eine Aktie = {p}. Das sind etwa {n} Aktien."},
    "man_star": {"en": "* typed by hand: no live price and no chart for this line.",
                 "fr": "* saisi à la main : pas de cours en direct ni de courbe pour cette ligne.",
                 "de": "* von Hand eingegeben: kein Live-Kurs und keine Kurve für diese Zeile."},
    "yes": {"en": "Yes", "fr": "Oui", "de": "Ja"},
    "no": {"en": "No", "fr": "Non", "de": "Nein"},
    # 4. Life and family
    "fam_t": {"en": "4. Life and family", "fr": "4. Vie et famille", "de": "4. Leben und Familie"},
    "fam_help": {"en": "Marriage, PACS, a new child: what changes for tax and for the family's protection.",
                 "fr": "Mariage, PACS, un enfant : ce qui change pour l'impôt et pour la protection de la famille.",
                 "de": "Heirat, PACS, ein Kind: was sich bei der Steuer und beim Schutz der Familie ändert."},
    "fam_union_t": {"en": "Marry or sign a PACS", "fr": "Se marier ou se pacser", "de": "Heiraten oder PACS schließen"},
    "fam_already": {"en": "Already married or in a PACS: one joint tax return.",
                    "fr": "Déjà mariés ou pacsés : une seule déclaration d'impôt commune.",
                    "de": "Bereits verheiratet oder im PACS: eine gemeinsame Steuererklärung."},
    "fam_partner": {"en": "Partner's taxable income", "fr": "Revenu imposable du partenaire", "de": "Steuerpflichtiges Einkommen des Partners"},
    "fam_partner_help": {"en": "The 'revenu net imposable' on the partner's tax notice.",
                         "fr": "Le « revenu net imposable » sur l'avis d'impôt du partenaire.",
                         "de": "Das 'revenu net imposable' auf dem Steuerbescheid des Partners."},
    "fam_sep": {"en": "Tax, two returns", "fr": "Impôt, deux déclarations", "de": "Steuer, zwei Erklärungen"},
    "fam_tog": {"en": "Tax, one joint return", "fr": "Impôt, déclaration commune", "de": "Steuer, gemeinsame Erklärung"},
    "fam_diff": {"en": "Difference", "fr": "Différence", "de": "Unterschied"},
    "fam_less": {"en": "less tax per year together", "fr": "d'impôt en moins par an ensemble", "de": "weniger Steuer pro Jahr zusammen"},
    "fam_more": {"en": "more tax per year together", "fr": "d'impôt en plus par an ensemble", "de": "mehr Steuer pro Jahr zusammen"},
    "fam_per_year": {"en": "per year", "fr": "par an", "de": "pro Jahr"},
    "fam_same_rule": {"en": "Marriage and PACS give the same income tax. The gain is big when the two incomes are very different, "
                            "zero when they are equal. Estimate with the 2026 brackets.",
                      "fr": "Mariage et PACS donnent le même impôt sur le revenu. Le gain est fort quand les deux revenus sont très "
                            "différents, nul quand ils sont égaux. Estimation avec le barème 2026.",
                      "de": "Heirat und PACS ergeben dieselbe Einkommensteuer. Der Vorteil ist groß bei sehr unterschiedlichen "
                            "Einkommen, null bei gleichen. Schätzung mit dem Tarif 2026."},
    "fam_mar": {"en": "Marriage", "fr": "Mariage", "de": "Ehe"},
    "fam_free": {"en": "Living together", "fr": "Union libre", "de": "Ohne Trauschein"},
    "fam_row_tax": {"en": "Income tax", "fr": "Impôt sur le revenu", "de": "Einkommensteuer"},
    "fam_joint": {"en": "One return", "fr": "Commune", "de": "Gemeinsam"},
    "fam_sep_short": {"en": "Two returns", "fr": "Séparée", "de": "Getrennt"},
    "fam_row_inh": {"en": "Inheritance tax between them", "fr": "Droits de succession entre eux", "de": "Erbschaftsteuer untereinander"},
    "fam_none": {"en": "None", "fr": "Aucun", "de": "Keine"},
    "fam_heavy": {"en": "Very high", "fr": "Très lourds", "de": "Sehr hoch"},
    "fam_row_heir": {"en": "Inherits without a will", "fr": "Hérite sans testament", "de": "Erbt ohne Testament"},
    "fam_will": {"en": "No: will needed", "fr": "Non : testament", "de": "Nein: Testament"},
    "fam_row_pension": {"en": "Survivor's pension", "fr": "Pension de réversion", "de": "Hinterbliebenenrente"},
    "fam_row_gift": {"en": "Gift without tax up to {a}", "fr": "Don sans droits jusqu'à {a}", "de": "Schenkung steuerfrei bis {a}"},
    "fam_table_src": {"en": "Sources: impots.gouv.fr (inheritance, gift allowance 80,724 € for spouse or PACS partner). "
                            "Civil effects (will, survivor's pension): check with a notary.",
                      "fr": "Sources : impots.gouv.fr (succession, abattement de 80 724 € entre époux ou partenaires de PACS). "
                            "Effets civils (testament, réversion) : à vérifier avec un notaire.",
                      "de": "Quellen: impots.gouv.fr (Erbschaft, Freibetrag 80.724 € für Ehe- und PACS-Partner). "
                            "Zivilrechtliche Folgen (Testament, Rente): mit einem Notar prüfen."},
    "fam_child_t": {"en": "One more child", "fr": "Un enfant de plus", "de": "Ein Kind mehr"},
    "fam_parts": {"en": "Tax parts", "fr": "Parts fiscales", "de": "Steueranteile"},
    "fam_parts_sub": {"en": "before → after", "fr": "avant → après", "de": "vorher → nachher"},
    "fam_notice": {"en": "on the tax notice", "fr": "sur l'avis d'impôt", "de": "laut Steuerbescheid"},
    "fam_estimate": {"en": "estimate", "fr": "estimation", "de": "Schätzung"},
    "fam_child_note": {"en": "1st and 2nd child: +0.5 part, 3rd and after: +1 part. Each half-part saves at most {cap} "
                             "per year (2026 rule, economie.gouv.fr). Single parent: special rules, not included.",
                       "fr": "1er et 2e enfant : +0,5 part, à partir du 3e : +1 part. Chaque demi-part fait gagner au plus {cap} "
                             "par an (règle 2026, economie.gouv.fr). Parent seul : règles spéciales, non incluses.",
                       "de": "1. und 2. Kind: +0,5 Anteil, ab dem 3.: +1 Anteil. Jeder halbe Anteil spart höchstens {cap} "
                             "pro Jahr (Regel 2026, economie.gouv.fr). Alleinerziehend: Sonderregeln, nicht enthalten."},
    "fam_q_t": {"en": "Questions to ask the client", "fr": "Questions à poser au client", "de": "Fragen an den Kunden"},
    "fam_q_always": {
        "en": ["Marriage contract or PACS agreement: which one? Who owns what?",
               "Is there a will? Who protects whom if one of you dies?",
               "Assurance-vie: is the beneficiary clause still right after a marriage, PACS or birth?",
               "Projects in the next 5 years: buying a home, children's studies, retirement?",
               "Emergency savings: how many months of spending?"],
        "fr": ["Contrat de mariage ou convention de PACS : lequel ? Qui possède quoi ?",
               "Existe-t-il un testament ? Qui protège qui en cas de décès ?",
               "Assurance-vie : la clause bénéficiaire est-elle à jour après un mariage, un PACS ou une naissance ?",
               "Projets à 5 ans : achat de la résidence principale, études des enfants, retraite ?",
               "Épargne de précaution : combien de mois de dépenses ?"],
        "de": ["Ehevertrag oder PACS-Vereinbarung: welche? Wem gehört was?",
               "Gibt es ein Testament? Wer schützt wen im Todesfall?",
               "Assurance-vie: Ist die Begünstigtenklausel nach Heirat, PACS oder Geburt noch richtig?",
               "Projekte in 5 Jahren: Hauptwohnsitz kaufen, Studium der Kinder, Ruhestand?",
               "Notgroschen: wie viele Monate Ausgaben?"]},
    "fam_q_kids": {"en": "Help the children now (gifts) or later (inheritance)? See part 5.",
                   "fr": "Aider les enfants maintenant (donation) ou plus tard (succession) ? Voir la partie 5.",
                   "de": "Kinder jetzt (Schenkung) oder später (Erbe) unterstützen? Siehe Teil 5."},
    "fam_q_single": {"en": "Living with a partner? Without marriage or PACS, the partner inherits nothing without a will.",
                     "fr": "En couple ? Sans mariage ni PACS, le partenaire n'hérite de rien sans testament.",
                     "de": "In einer Partnerschaft? Ohne Heirat oder PACS erbt der Partner ohne Testament nichts."},
    "fam_q_70": {"en": "Assurance-vie: money paid in before 70 gets a better inheritance treatment. Plan now?",
                 "fr": "Assurance-vie : les versements avant 70 ans sont mieux traités à la succession. On s'en occupe maintenant ?",
                 "de": "Assurance-vie: Einzahlungen vor 70 werden beim Erbe besser behandelt. Jetzt planen?"},
    # 5. Giving
    "give_t": {"en": "5. Gifts and passing on wealth", "fr": "5. Dons et transmission", "de": "5. Spenden und Vermögensübertragung"},
    "give_charity_t": {"en": "Gifts to associations and foundations", "fr": "Dons aux associations et fondations",
                       "de": "Spenden an Vereine und Stiftungen"},
    "give_66": {"en": "General interest gifts", "fr": "Dons d'intérêt général", "de": "Gemeinnützige Spenden"},
    "give_66_help": {"en": "Associations or foundations of public interest: 66% off your income tax.",
                     "fr": "Associations ou fondations d'intérêt général : 66 % en moins sur l'impôt.",
                     "de": "Gemeinnützige Vereine oder Stiftungen: 66 % weniger Einkommensteuer."},
    "give_75": {"en": "Help to people in difficulty", "fr": "Aide aux personnes en difficulté", "de": "Hilfe für Bedürftige"},
    "give_75_help": {"en": "Free meals, care or housing (for example Restos du Cœur): 75% up to 2,000 €.",
                     "fr": "Repas, soins ou logement gratuits (par exemple Restos du Cœur) : 75 % jusqu'à 2 000 €.",
                     "de": "Kostenlose Mahlzeiten, Pflege oder Unterkunft: 75 % bis 2.000 €."},
    "give_given": {"en": "Given", "fr": "Donné", "de": "Gespendet"},
    "give_red": {"en": "Tax reduction", "fr": "Réduction d'impôt", "de": "Steuerermäßigung"},
    "give_red_sub": {"en": "this year", "fr": "cette année", "de": "dieses Jahr"},
    "give_cost": {"en": "Real cost", "fr": "Coût réel", "de": "Echte Kosten"},
    "give_cost_sub": {"en": "for the client", "fr": "pour le client", "de": "für den Kunden"},
    "give_carry": {"en": "Moved to next years", "fr": "Reporté", "de": "Vorgetragen"},
    "give_carry_sub": {"en": "over 5 years", "fr": "sur 5 ans", "de": "über 5 Jahre"},
    "give_lost": {"en": "The reduction cannot be more than the tax ({t}): the rest is lost this year.",
                  "fr": "La réduction ne peut pas dépasser l'impôt ({t}) : le surplus est perdu cette année.",
                  "de": "Die Ermäßigung kann nicht höher sein als die Steuer ({t}): der Rest verfällt dieses Jahr."},
    "give_note": {"en": "75% up to {c}, then 66%. Gifts count up to 20% of taxable income ({l}), the rest moves to the "
                        "next 5 years. A tax receipt is needed. Source: legifiscal.fr, CGI art. 200.",
                  "fr": "75 % jusqu'à {c}, puis 66 %. Les dons comptent jusqu'à 20 % du revenu imposable ({l}), le reste est "
                        "reporté sur 5 ans. Il faut un reçu fiscal. Source : legifiscal.fr, CGI art. 200.",
                  "de": "75 % bis {c}, dann 66 %. Spenden zählen bis 20 % des steuerpflichtigen Einkommens ({l}), der Rest "
                        "wird 5 Jahre vorgetragen. Eine Spendenquittung ist nötig. Quelle: legifiscal.fr, CGI Art. 200."},
    "give_kids_t": {"en": "Give to the children", "fr": "Donner aux enfants", "de": "Den Kindern schenken"},
    "give_no_kids": {"en": "No children in the profile.", "fr": "Pas d'enfant dans le profil.", "de": "Keine Kinder im Profil."},
    "give_per_child": {"en": "Amount for each child", "fr": "Montant pour chaque enfant", "de": "Betrag pro Kind"},
    "give_790g": {"en": "Gift of money, extra {a}", "fr": "Don d'argent, {a} en plus", "de": "Geldschenkung, {a} zusätzlich"},
    "give_790g_help": {"en": "Don familial (CGI art. 790 G): giver under 80, child an adult.",
                       "fr": "Don familial (CGI art. 790 G) : donateur de moins de 80 ans, enfant majeur.",
                       "de": "Don familial (CGI Art. 790 G): Schenker unter 80, Kind volljährig."},
    "give_home": {"en": "Money for a home, extra {a}", "fr": "Argent pour un logement, {a} en plus",
                  "de": "Geld für eine Wohnung, {a} zusätzlich"},
    "give_home_help": {"en": "CGI art. 790 A bis: buy or build the main home, or energy works, within 6 months. Ends 31 Dec 2026.",
                       "fr": "CGI art. 790 A bis : achat ou construction de la résidence principale, ou travaux énergétiques, "
                             "dans les 6 mois. Fin le 31/12/2026.",
                       "de": "CGI Art. 790 A bis: Kauf oder Bau des Hauptwohnsitzes oder Energiearbeiten, binnen 6 Monaten. "
                             "Ende 31.12.2026."},
    "give_total": {"en": "Total given", "fr": "Total donné", "de": "Gesamt geschenkt"},
    "give_total_sub": {"en": "{n} child(ren), {g} giver(s)", "fr": "{n} enfant(s), {g} donateur(s)", "de": "{n} Kind(er), {g} Schenker"},
    "give_free": {"en": "Without tax", "fr": "Sans droits", "de": "Steuerfrei"},
    "give_free_sub": {"en": "thanks to the allowances", "fr": "grâce aux abattements", "de": "dank Freibeträgen"},
    "give_duties": {"en": "Gift tax", "fr": "Droits de donation", "de": "Schenkungsteuer"},
    "give_rate": {"en": "{r} of the total", "fr": "{r} du total", "de": "{r} der Summe"},
    "give_home_window": {"en": "Only {d} days left for the home gift ({a} more per giver without tax). Talk about it now.",
                         "fr": "Plus que {d} jours pour le don logement ({a} de plus par donateur sans droits). À aborder maintenant.",
                         "de": "Nur noch {d} Tage für die Wohnungsschenkung ({a} mehr pro Schenker steuerfrei). Jetzt ansprechen."},
    "give_kids_note": {"en": "{a} per parent and per child without tax, again every 15 years. Above: 5% to 45%. "
                             "Source: impots.gouv.fr. A notary writes the gift deed.",
                       "fr": "{a} par parent et par enfant sans droits, à nouveau tous les 15 ans. Au-delà : de 5 % à 45 %. "
                             "Source : impots.gouv.fr. Le notaire rédige l'acte.",
                       "de": "{a} pro Elternteil und Kind steuerfrei, alle 15 Jahre erneut. Darüber: 5 % bis 45 %. "
                             "Quelle: impots.gouv.fr. Der Notar erstellt die Urkunde."},
})
