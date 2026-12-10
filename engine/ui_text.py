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
    "more_flags": {"en": "+ {n} more in the Advisor flags tab.", "fr": "+ {n} autre(s) dans l'onglet Alertes.",
                   "de": "+ {n} weitere im Tab Berater-Hinweise."},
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
