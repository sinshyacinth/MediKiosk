const state = {
  language: localStorage.getItem("mk_lang") || "en",
  route: "dashboard",
  month: 4,
  year: 2026,
  selectedDate: 22,
  recognition: null,
  uploadedFiles: []
};

const registeredPatient = (() => {
  try { return JSON.parse(localStorage.getItem("mk_demo_registration")) || {}; }
  catch (e) { return {}; }
})();
const patientDisplay = {
  name: registeredPatient.name || "Ramesh Gupta",
  age: registeredPatient.age ? `${registeredPatient.age} years` : "32 years",
  gender: registeredPatient.gender || "Male",
  height: registeredPatient.height ? `${registeredPatient.height} cm` : "170 cm",
  weight: registeredPatient.weight ? `${registeredPatient.weight} kg` : "68 kg",
  blood: registeredPatient.blood || "O+",
  contact: registeredPatient.contact || "+91 98765 43210\nramesh.gupta@example.com",
  abha: registeredPatient.abha || "91-1234-5678-9012"
};

const translations = {
  en: {
    dashboard:"Dashboard", patientJourney:"PATIENT JOURNEY", startIntake:"Start New Intake",
    talkAI:"Talk with AI Assistant", appointments:"My Appointments", upcomingHistory:"Upcoming & History",
    records:"My Records", historyDocuments:"History & Documents", healthSummary:"Health Summary",
    clinicalSummary:"Clinical History Summary", helpSupport:"HELP & SUPPORT", help:"Help & Support",
    getAssistance:"Get Assistance", tips:"Health Tips", wellness:"Wellness & Guidance", settings:"Settings",
    languagePrivacy:"Language, Privacy & More", secure:"Your data is safe and secure", welcome:"Welcome back,",
    heroTitle:"Hi, welcome to MediKiosk!", heroText:"I'm your AI Health Assistant. I'll help you record your medical history, understand your health and prepare a summary for your doctor.",
    startTalking:"Start Talking with AI", takes:"Takes 5–10 minutes", uploadDocuments:"Upload Documents", updatedToday:"Updated today",
    recordsCard:"Records", documentsDigitized:"Documents digitized", appointmentsCard:"Appointments", upcoming:"Upcoming",
    summaryCard:"Clinical Summary", updated:"Updated", intakeProgress:"Intake Progress", intakeSub:"Complete your health information step by step",
    consent:"Consent", completed:"Completed", personalInfo:"Personal Info", medicalHistory:"Medical History", inProgress:"In Progress",
    documents:"Documents", reviewSubmit:"Review & Submit", pending:"Pending", continueIntake:"Continue Intake →",
    todaysAppointment:"Today's Appointment", viewAll:"View All", confirmed:"Confirmed", viewDetails:"View Details",
    reminder:"Please complete your intake before your appointment to help the doctor understand you better.",
    recentDocs:"Recent Uploaded Documents", extracted:"Extracted", uploadMore:"Upload More Documents",
    historyCalendar:"Patient History Calendar", today:"Today", viewHistory:"View Full History →", quickAccess:"Quick Access",
    bookAppointment:"Book Appointment", checkHistory:"Check My History", downloadReports:"Download Reports", talkAssistant:"Talk to AI Assistant",
    aiIntakeTitle:"AI Clinical Intake", aiIntakeText:"Tell me about your health concern in your own words. You can speak in English or Hindi.",
    readyListening:"Ready to listen", startVoice:"Start Voice", stop:"Stop", saveContinue:"Save & Continue →",
    uploadTitle:"Upload Medical Documents", uploadText:"Upload prescriptions, lab reports or discharge summaries. The files will appear in your records.",
    chooseFiles:"Choose documents", supported:"PDF, JPG, PNG and WEBP supported", addRecords:"Add to Records",
    appointmentsTitle:"My Appointments", appointmentsSub:"Manage upcoming consultations and review your appointment history.",
    bookNew:"Book New Appointment", upcomingTitle:"Upcoming Appointment", historyTitle:"Appointment History",
    recordsTitle:"My Medical Records", recordsSub:"Your digitized prescriptions, lab reports and clinical documents in one place.",
    uploadNew:"Upload New Documents", summaryTitle:"Clinical Health Summary", summarySub:"A physician-ready draft based on your completed intake and uploaded documents.",
    editSummary:"Edit Summary", printSummary:"Print Summary", chiefComplaint:"Chief Complaint", hpi:"History of Present Illness",
    pastHistory:"Past Medical / Surgical History", medicines:"Current Medicines & Allergies", family:"Family History", ros:"Review of Systems",
    noKnown:"No known allergies reported.", helpTitle:"Help & Support", helpSub:"Get quick assistance while using MediKiosk.",
    voiceHelp:"Voice assistant", voiceHelpText:"Use Start Voice in the AI Intake window. Chrome and Edge provide the best browser support.",
    privacyHelp:"Privacy & consent", privacyHelpText:"Your clinical information should only be shared after the required consent flow is completed.",
    tipsTitle:"Health Tips", tipsSub:"General wellness guidance. These are not a substitute for medical advice.",
    hydration:"Stay Hydrated", hydrationText:"Drink water regularly unless your clinician has advised a fluid restriction.",
    medicinesTip:"Keep a Medicine List", medicinesText:"Keep an up-to-date list of medicines, doses and allergies for every consultation.",
    emergency:"Emergency Symptoms", emergencyText:"For severe chest pain, difficulty breathing, sudden weakness or loss of consciousness, seek urgent medical care.",
    settingsTitle:"Settings", settingsSub:"Manage language, privacy and dashboard preferences.",
    voiceToggle:"Voice Assistant", voiceToggleText:"Allow browser voice prompts during intake.", allowConsent:"Allow Consent", allowConsentText:"Allow your health information to be shared after the required consent flow.", notifications:"Notifications",
    notificationsText:"Show appointment and intake reminders.", privacy:"Privacy Mode", privacyText:"Hide sensitive details on the dashboard until selected.",
    english:"English", hindi:"हिंदी", brandTag:"AI-Powered Clinical Intake", playVoice:"Play voice", prevMonth:"Previous month", nextMonth:"Next month", openMenu:"Open menu", profile:"Profile", abhaIdLabel:"ABHA ID", aiPowered:"AI-powered", secureShort:"Secure", private:"Private", connectedABDM:"Connected to ABDM", allRights:"All rights reserved.", robotAssistant:"MediKiosk AI robot assistant", patientName: patientDisplay.name, patientInitials: (patientDisplay.name.split(/\s+/).map(x=>x[0]).join("").slice(0,2) || "RG").toUpperCase(), ageLabel:"Age", patientAge: patientDisplay.age, genderLabel:"Gender", male:"Male", mobileLabel:"Mobile", doctorName:"Dr. Anjali Sharma", doctorRole:"General Physician", doctorRoom:"OPD – 2, Room 12", hospital:"City Care Hospital", building:"Main Building", calendarLegend:"● Consultation   ● Lab Report   ● Prescription", sun:"Sun", mon:"Mon", tue:"Tue", wed:"Wed", thu:"Thu", fri:"Fri", sat:"Sat", chestPain:"Chest pain", fever:"Fever", headache:"Headache", appointmentDate:"24 May 2026", appointmentTime:"10:30 AM", am:"AM", bookingDescription:"Choose a department, doctor and available consultation slot. This demo keeps booking local until a backend is connected.", appointmentHistory1:"18 May 2026 · General Medicine", appointmentHistory2:"03 Apr 2026 · Follow-up", appointmentHistory3:"12 Feb 2026 · General Medicine", docPrescription:"Prescription – 20 May 2026", docLab:"Lab Report – 18 May 2026", docDischarge:"Discharge Summary", docCBC:"CBC Report – 08 Apr 2026", diagnostics:"City Care Diagnostics", summaryChest:"Chest discomfort for 2 days", summaryHpi:"Intermittent discomfort; patient reports symptoms worsen with exertion. Further physician assessment required.", summaryPast:"No major past medical or surgical history entered in this demo.", summaryMeds:"No known allergies reported. Medication list pending verification.", summaryFamily:"Family history captured during intake; physician verification required.", summaryRos:"Review of systems captured by the AI intake flow; red-flag responses should be reviewed before consultation.", languageLabel:"Language", languageOptions:"English / Hindi", noActivity:"No recorded activity", futureRecords:"Your future records will appear here.", recordActivity:"Medical record activity", tapAnother:"Tap another date to view its timeline.", consultation:"Consultation", labReport:"Lab Report", prescription:"Prescription", bookingReady:"Booking flow ready for backend integration.", appointmentConfirmed:"Appointment confirmed for 10:30 AM, 24 May 2026.", profileReady:"Profile menu ready for account integration.", profileDetails:"Profile Details", nameLabel:"Name", ageLabel2:"Age", genderLabel2:"Gender", heightLabel:"Height", weightLabel:"Weight", bloodGroupLabel:"Blood Group", contactLabel:"Phone / Email", abhaProfileLabel:"ABHA ID", emailValue:"ramesh.gupta@example.com", heightValue:"170 cm", weightValue:"68 kg", bloodGroupValue:"O+", logout:"Logout", logoutMessage:"You have been logged out of this demo.", voiceUnsupported:"Voice playback is not supported here.", browserVoice:"Use Chrome or Edge for browser voice input.", responseRequired:"Please speak or enter a response first.", responseSaved:"Response saved. Next clinical question is ready.", chooseAtLeast:"Please choose at least one document.", docsAdded:"document(s) added. OCR/AI processing can be connected next.", docsAddedHi:"दस्तावेज़ जोड़ दिए गए। OCR/AI प्रोसेसिंग अगला चरण है।", updatedDate:"22 May 2026", doctorShort:"Dr. R. Sharma", dischargeDate:"14 May 2026", summaryEditable:"Summary is editable after connecting your patient API.",
    bookingIntro:"Choose your consultation details. Your saved profile information is filled in automatically.", appointmentTypeLabel:"Appointment Type", selectOption:"Select", newConsultation:"New Consultation", followUp:"Follow-up Consultation", specialistConsultation:"Specialist Consultation", diagnosticAppointment:"Diagnostic / Test", specialtyLabel:"Department / Specialty", doctorLabel:"Doctor", doctorSeema:"Dr. Seema Verma", modeLabel:"Consultation Mode", inPerson:"In-person", videoConsultation:"Video Consultation", dateLabel:"Date", timeLabel:"Available Time", patientDetails:"Patient Details", reasonLabel:"Reason for Appointment", urgencyLabel:"Urgency", routine:"Routine", soon:"Soon", urgent:"Urgent", supportingDocsLabel:"Supporting Documents (Optional)", bookingNote:"Your profile details will be shared with the selected care team for this appointment.", confirmAppointment:"Confirm Appointment", bookingSuccess:"Appointment request submitted successfully.", bookingValidation:"Please complete all required appointment details.", bookingReasonValidation:"Please enter the reason for your appointment.",
    
  },
  hi: {
    dashboard:"डैशबोर्ड", patientJourney:"मरीज़ की प्रक्रिया", startIntake:"नई जानकारी शुरू करें",
    talkAI:"AI सहायक से बात करें", appointments:"मेरी अपॉइंटमेंट", upcomingHistory:"आगामी और इतिहास",
    records:"मेरे रिकॉर्ड", historyDocuments:"इतिहास और दस्तावेज़", healthSummary:"स्वास्थ्य सारांश",
    clinicalSummary:"क्लिनिकल इतिहास सारांश", helpSupport:"सहायता", help:"मदद और सहायता",
    getAssistance:"सहायता प्राप्त करें", tips:"स्वास्थ्य सुझाव", wellness:"स्वास्थ्य और मार्गदर्शन", settings:"सेटिंग्स",
    languagePrivacy:"भाषा, गोपनीयता और अन्य", secure:"आपका डेटा सुरक्षित है", welcome:"वापसी पर स्वागत है,",
    heroTitle:"नमस्ते, MediKiosk में आपका स्वागत है!", heroText:"मैं आपका AI स्वास्थ्य सहायक हूँ। मैं आपकी मेडिकल हिस्ट्री रिकॉर्ड करने, स्वास्थ्य जानकारी समझने और डॉक्टर के लिए सारांश तैयार करने में मदद करूंगा।",
    startTalking:"AI से बात करना शुरू करें", takes:"5–10 मिनट लगते हैं", uploadDocuments:"दस्तावेज़ अपलोड करें", updatedToday:"आज अपडेट किया गया",
    recordsCard:"रिकॉर्ड", documentsDigitized:"दस्तावेज़ डिजिटाइज़ किए गए", appointmentsCard:"अपॉइंटमेंट", upcoming:"आगामी",
    summaryCard:"क्लिनिकल सारांश", updated:"अपडेट किया गया", intakeProgress:"जानकारी की प्रगति", intakeSub:"अपनी स्वास्थ्य जानकारी चरण-दर-चरण पूरी करें",
    consent:"सहमति", completed:"पूरा", personalInfo:"व्यक्तिगत जानकारी", medicalHistory:"मेडिकल हिस्ट्री", inProgress:"जारी है",
    documents:"दस्तावेज़", reviewSubmit:"समीक्षा और सबमिट", pending:"बाकी", continueIntake:"जानकारी जारी रखें →",
    todaysAppointment:"आज की अपॉइंटमेंट", viewAll:"सभी देखें", confirmed:"पुष्टि हो गई", viewDetails:"विवरण देखें",
    reminder:"कृपया अपनी अपॉइंटमेंट से पहले जानकारी पूरी करें ताकि डॉक्टर आपको बेहतर समझ सकें।",
    recentDocs:"हाल ही में अपलोड किए गए दस्तावेज़", extracted:"निकाला गया", uploadMore:"और दस्तावेज़ अपलोड करें",
    historyCalendar:"मरीज़ का इतिहास कैलेंडर", today:"आज", viewHistory:"पूरा इतिहास देखें →", quickAccess:"त्वरित पहुंच",
    bookAppointment:"अपॉइंटमेंट बुक करें", checkHistory:"मेरा इतिहास देखें", downloadReports:"रिपोर्ट डाउनलोड करें", talkAssistant:"AI सहायक से बात करें",
    aiIntakeTitle:"AI क्लिनिकल जानकारी", aiIntakeText:"अपनी स्वास्थ्य समस्या अपने शब्दों में बताएं। आप हिंदी या अंग्रेज़ी में बोल सकते हैं।",
    readyListening:"सुनने के लिए तैयार", startVoice:"आवाज़ शुरू करें", stop:"रोकें", saveContinue:"सेव करें और जारी रखें →",
    uploadTitle:"मेडिकल दस्तावेज़ अपलोड करें", uploadText:"प्रिस्क्रिप्शन, लैब रिपोर्ट या डिस्चार्ज सारांश अपलोड करें। फाइलें आपके रिकॉर्ड में दिखाई देंगी।",
    chooseFiles:"दस्तावेज़ चुनें", supported:"PDF, JPG, PNG और WEBP समर्थित", addRecords:"रिकॉर्ड में जोड़ें",
    appointmentsTitle:"मेरी अपॉइंटमेंट", appointmentsSub:"आगामी परामर्श संभालें और अपनी अपॉइंटमेंट हिस्ट्री देखें।",
    bookNew:"नई अपॉइंटमेंट बुक करें", upcomingTitle:"आगामी अपॉइंटमेंट", historyTitle:"अपॉइंटमेंट इतिहास",
    recordsTitle:"मेरे मेडिकल रिकॉर्ड", recordsSub:"आपके प्रिस्क्रिप्शन, लैब रिपोर्ट और क्लिनिकल दस्तावेज़ एक जगह।",
    uploadNew:"नए दस्तावेज़ अपलोड करें", summaryTitle:"क्लिनिकल स्वास्थ्य सारांश", summarySub:"आपकी पूरी की गई जानकारी और अपलोड किए गए दस्तावेज़ों पर आधारित डॉक्टर-तैयार ड्राफ्ट।",
    editSummary:"सारांश संपादित करें", printSummary:"सारांश प्रिंट करें", chiefComplaint:"मुख्य शिकायत", hpi:"वर्तमान बीमारी का इतिहास",
    pastHistory:"पिछला मेडिकल / सर्जिकल इतिहास", medicines:"वर्तमान दवाएं और एलर्जी", family:"पारिवारिक इतिहास", ros:"सिस्टम समीक्षा",
    noKnown:"कोई ज्ञात एलर्जी रिपोर्ट नहीं की गई।", helpTitle:"मदद और सहायता", helpSub:"MediKiosk इस्तेमाल करते समय तुरंत सहायता पाएं।",
    voiceHelp:"वॉइस सहायक", voiceHelpText:"AI जानकारी विंडो में Start Voice का उपयोग करें। Chrome और Edge में बेहतर ब्राउज़र सपोर्ट मिलता है।",
    privacyHelp:"गोपनीयता और सहमति", privacyHelpText:"आवश्यक सहमति पूरी होने के बाद ही आपकी क्लिनिकल जानकारी साझा की जानी चाहिए।",
    tipsTitle:"स्वास्थ्य सुझाव", tipsSub:"सामान्य स्वास्थ्य मार्गदर्शन। यह चिकित्सा सलाह का विकल्प नहीं है।",
    hydration:"पानी पीते रहें", hydrationText:"नियमित रूप से पानी पिएं, जब तक आपके डॉक्टर ने तरल पदार्थ सीमित करने की सलाह न दी हो।",
    medicinesTip:"दवाओं की सूची रखें", medicinesText:"हर परामर्श के लिए दवाओं, खुराक और एलर्जी की अद्यतन सूची रखें।",
    emergency:"आपातकालीन लक्षण", emergencyText:"तेज़ सीने का दर्द, सांस लेने में कठिनाई, अचानक कमजोरी या बेहोशी होने पर तुरंत चिकित्सा सहायता लें।",
    settingsTitle:"सेटिंग्स", settingsSub:"भाषा, गोपनीयता और डैशबोर्ड प्राथमिकताएं संभालें।",
    voiceToggle:"वॉइस सहायक", voiceToggleText:"जानकारी लेते समय ब्राउज़र वॉइस प्रॉम्प्ट की अनुमति दें।", allowConsent:"सहमति की अनुमति दें", allowConsentText:"आवश्यक सहमति प्रक्रिया के बाद अपनी स्वास्थ्य जानकारी साझा करने की अनुमति दें।", notifications:"सूचनाएं",
    notificationsText:"अपॉइंटमेंट और जानकारी की याद दिलाने वाली सूचनाएं दिखाएं।", privacy:"गोपनीयता मोड",
    privacyText:"चुने जाने तक डैशबोर्ड पर संवेदनशील विवरण छिपाएं।", english:"English", hindi:"हिंदी", brandTag:"AI-संचालित क्लिनिकल जानकारी", playVoice:"आवाज़ चलाएं", prevMonth:"पिछला महीना", nextMonth:"अगला महीना", openMenu:"मेनू खोलें", profile:"प्रोफ़ाइल", abhaIdLabel:"आभा आईडी", aiPowered:"AI-संचालित", secureShort:"सुरक्षित", private:"निजी", connectedABDM:"ABDM से जुड़ा", allRights:"सर्वाधिकार सुरक्षित।", robotAssistant:"MediKiosk AI रोबोट सहायक", patientName:"रमेश गुप्ता", patientInitials:"रग", ageLabel:"उम्र", patientAge:"32 वर्ष", genderLabel:"लिंग", male:"पुरुष", mobileLabel:"मोबाइल", doctorName:"डॉ. अंजलि शर्मा", doctorRole:"जनरल फिजिशियन", doctorRoom:"ओपीडी – 2, कमरा 12", hospital:"सिटी केयर हॉस्पिटल", building:"मुख्य भवन", calendarLegend:"● परामर्श   ● लैब रिपोर्ट   ● प्रिस्क्रिप्शन", sun:"रवि", mon:"सोम", tue:"मंगल", wed:"बुध", thu:"गुरु", fri:"शुक्र", sat:"शनि", chestPain:"सीने में दर्द", fever:"बुखार", headache:"सिरदर्द", appointmentDate:"24 मई 2026", appointmentTime:"सुबह 10:30 बजे", am:"सुबह", bookingDescription:"विभाग, डॉक्टर और उपलब्ध परामर्श समय चुनें। यह डेमो बैकएंड जुड़ने तक बुकिंग को स्थानीय रखता है।", appointmentHistory1:"18 मई 2026 · जनरल मेडिसिन", appointmentHistory2:"03 अप्रैल 2026 · फॉलो-अप", appointmentHistory3:"12 फ़रवरी 2026 · जनरल मेडिसिन", docPrescription:"प्रिस्क्रिप्शन – 20 मई 2026", docLab:"लैब रिपोर्ट – 18 मई 2026", docDischarge:"डिस्चार्ज सारांश", docCBC:"सीबीसी रिपोर्ट – 08 अप्रैल 2026", diagnostics:"सिटी केयर डायग्नोस्टिक्स", summaryChest:"2 दिनों से सीने में असहजता", summaryHpi:"बीच-बीच में असहजता; रोगी के अनुसार मेहनत करने पर लक्षण बढ़ते हैं। आगे डॉक्टर की जांच आवश्यक है।", summaryPast:"इस डेमो में कोई बड़ी पिछली मेडिकल या सर्जिकल हिस्ट्री दर्ज नहीं है।", summaryMeds:"कोई ज्ञात एलर्जी रिपोर्ट नहीं की गई। दवाओं की सूची का सत्यापन बाकी है।", summaryFamily:"परिवार की हिस्ट्री जानकारी लेते समय दर्ज की गई; डॉक्टर द्वारा सत्यापन आवश्यक है।", summaryRos:"AI जानकारी प्रक्रिया द्वारा सिस्टम की समीक्षा दर्ज की गई है; परामर्श से पहले चेतावनी वाले उत्तरों की समीक्षा की जानी चाहिए।", languageLabel:"भाषा", languageOptions:"अंग्रेज़ी / हिंदी", noActivity:"कोई रिकॉर्ड की गई गतिविधि नहीं", futureRecords:"आपके भविष्य के रिकॉर्ड यहाँ दिखाई देंगे।", recordActivity:"मेडिकल रिकॉर्ड गतिविधि", tapAnother:"टाइमलाइन देखने के लिए कोई दूसरी तारीख चुनें।", consultation:"परामर्श", labReport:"लैब रिपोर्ट", prescription:"प्रिस्क्रिप्शन", bookingReady:"बुकिंग फ्लो बैकएंड इंटीग्रेशन के लिए तैयार है।", appointmentConfirmed:"24 मई 2026, सुबह 10:30 बजे की अपॉइंटमेंट की पुष्टि हो गई है।", profileReady:"प्रोफ़ाइल मेनू अकाउंट इंटीग्रेशन के लिए तैयार है।", profileDetails:"प्रोफ़ाइल विवरण", nameLabel:"नाम", ageLabel2:"उम्र", genderLabel2:"लिंग", heightLabel:"कद", weightLabel:"वजन", bloodGroupLabel:"ब्लड ग्रुप", contactLabel:"मोबाइल / ईमेल", abhaProfileLabel:"आभा आईडी", emailValue:"ramesh.gupta@example.com", heightValue:"170 सेमी", weightValue:"68 किग्रा", bloodGroupValue:"O+", logout:"लॉग आउट", logoutMessage:"आप इस डेमो से लॉग आउट हो गए हैं।", voiceUnsupported:"इस ब्राउज़र में आवाज़ चलाने की सुविधा उपलब्ध नहीं है।", browserVoice:"ब्राउज़र वॉइस इनपुट के लिए Chrome या Edge इस्तेमाल करें।", responseRequired:"कृपया पहले बोलें या अपना उत्तर लिखें।", responseSaved:"उत्तर सेव हो गया। अगला क्लिनिकल प्रश्न तैयार है।", chooseAtLeast:"कृपया कम से कम एक दस्तावेज़ चुनें।", docsAdded:"दस्तावेज़ जोड़ दिए गए। OCR/AI प्रोसेसिंग अगला चरण है।", updatedDate:"22 मई 2026", doctorShort:"डॉ. आर. शर्मा", dischargeDate:"14 मई 2026", summaryEditable:"पेशेंट API कनेक्ट करने के बाद सारांश संपादित किया जा सकता है।",
    bookingIntro:"अपॉइंटमेंट की जानकारी चुनें। आपकी सेव की गई प्रोफ़ाइल जानकारी अपने आप भर दी जाएगी।", appointmentTypeLabel:"अपॉइंटमेंट का प्रकार", selectOption:"चुनें", newConsultation:"नया परामर्श", followUp:"फॉलो-अप परामर्श", specialistConsultation:"विशेषज्ञ परामर्श", diagnosticAppointment:"जांच / टेस्ट", specialtyLabel:"विभाग / विशेषज्ञता", doctorLabel:"डॉक्टर", doctorSeema:"डॉ. सीमा वर्मा", modeLabel:"परामर्श का तरीका", inPerson:"अस्पताल में", videoConsultation:"वीडियो परामर्श", dateLabel:"तारीख", timeLabel:"उपलब्ध समय", patientDetails:"मरीज़ की जानकारी", reasonLabel:"अपॉइंटमेंट का कारण", urgencyLabel:"तत्कालता", routine:"सामान्य", soon:"जल्द", urgent:"तत्काल", supportingDocsLabel:"सहायक दस्तावेज़ (वैकल्पिक)", bookingNote:"आपकी प्रोफ़ाइल जानकारी इस अपॉइंटमेंट के लिए चुनी गई चिकित्सा टीम के साथ साझा की जाएगी।", confirmAppointment:"अपॉइंटमेंट की पुष्टि करें", bookingSuccess:"अपॉइंटमेंट का अनुरोध सफलतापूर्वक भेज दिया गया।", bookingValidation:"कृपया सभी आवश्यक अपॉइंटमेंट जानकारी पूरी करें।", bookingReasonValidation:"कृपया अपनी अपॉइंटमेंट का कारण बताएं।",
    
  }
};

const page = document.getElementById("page");
const toastEl = document.getElementById("toast");

function t(key){ return translations[state.language][key] ?? key; }
function applyRegisteredProfile(){
  const values={
    profileName:patientDisplay.name, profileAge:patientDisplay.age, profileGender:patientDisplay.gender,
    profileHeight:patientDisplay.height, profileWeight:patientDisplay.weight, profileBlood:patientDisplay.blood,
    profileContact:patientDisplay.contact, profileAbha:patientDisplay.abha,
    bookingPatientName:patientDisplay.name, bookingPatientAge:patientDisplay.age, bookingPatientGender:patientDisplay.gender,
    bookingPatientContact:patientDisplay.contact, bookingPatientAbha:patientDisplay.abha
  };
  Object.entries(values).forEach(([id,value])=>{const el=document.getElementById(id);if(el)el.innerHTML=esc(value).replace(/\n/g,"<br>");});
}

function applyStaticTranslations(){
  applyRegisteredProfile();
  document.querySelectorAll("[data-i18n]").forEach(el=>{ el.textContent=t(el.dataset.i18n); });
  document.querySelectorAll("[data-i18n-aria]").forEach(el=>{ el.setAttribute("aria-label",t(el.dataset.i18nAria)); });
  document.querySelectorAll("[data-i18n-title]").forEach(el=>{ el.setAttribute("title",t(el.dataset.i18nTitle)); });
  document.querySelectorAll("[data-i18n-alt]").forEach(el=>{ el.setAttribute("alt",t(el.dataset.i18nAlt)); });
  const speechText=document.getElementById("speechText");
  if(speechText) speechText.placeholder=state.language==="en" ? speechText.dataset.placeholderEn : speechText.dataset.placeholderHi;
  const appointmentReason=document.getElementById("appointmentReason");
  if(appointmentReason) appointmentReason.placeholder=state.language==="en" ? appointmentReason.dataset.placeholderEn : appointmentReason.dataset.placeholderHi;
  const label=document.getElementById("languageLabel");
  if(label) label.textContent=state.language==="en" ? t("english") : t("hindi");
  const patientName=document.getElementById("patientName");
  if(patientName) patientName.textContent=t("patientName");
  const patientAvatar=document.getElementById("patientAvatar");
  if(patientAvatar) patientAvatar.textContent=t("patientInitials");
  const profileButton=document.getElementById("profileButton");
  if(profileButton) profileButton.textContent=t("patientInitials");
  document.querySelectorAll(".chip[data-answer-en]").forEach(chip=>{ chip.textContent=t(chip.dataset.i18n); chip.dataset.answer=state.language==="en" ? chip.dataset.answerEn : chip.dataset.answerHi; });
}
function esc(value){
  return String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[c]));
}
function toast(message){
  toastEl.textContent = message;
  toastEl.classList.add("show");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(()=>toastEl.classList.remove("show"),2200);
}
function closeModal(id){ document.getElementById(id)?.classList.add("hidden"); }
function openModal(id){ document.getElementById(id)?.classList.remove("hidden"); }

function routeTitle(key, sub){
  return `<div class="route-header"><div><h2>${t(key)}</h2><p>${t(sub)}</p></div></div>`;
}

function renderDashboard(){
  page.innerHTML = `
  <div class="view">
    <div class="hero-grid">
      <section class="hero">
        <div class="robot-stage" aria-label="${t("robotAssistant")}">
          <img class="robot-image" src="assets/robot.png" alt="${t("robotAssistant")}" />
        </div>
        <div class="hero-copy">
          <div class="speech">
            <strong>${t("heroTitle")}</strong>
            <p>${t("heroText")}</p>
            <button class="speak" id="welcomeSpeak" title="Play voice" data-i18n-title="playVoice">🔊</button>
          </div>
          <button class="btn primary" id="heroStart">◉ &nbsp; ${t("startTalking")} &nbsp;→</button>
          <div class="hero-note">${t("takes")}</div>
        </div>
      </section>

      <section class="stats">
        <button class="stat" data-route="records"><div class="icon">▣</div><b>${t("uploadDocuments")}</b><strong>↑</strong><small>${t("updatedToday")}</small></button>
        <button class="stat" data-route="records"><div class="icon">▤</div><b>${t("recordsCard")}</b><strong>12</strong><small>${t("documentsDigitized")}</small></button>
        <button class="stat" data-route="appointments"><div class="icon">▦</div><b>${t("appointmentsCard")}</b><strong>2</strong><small>${t("upcoming")}</small></button>
        <button class="stat" data-route="summary"><div class="icon">▥</div><b>${t("summaryCard")}</b><strong class="tiny">${t("updated")}</strong><small>${t("updatedDate")}</small></button>
      </section>
    </div>

    <div class="grid">
      <section class="card">
        <div class="card-head"><div><h2>${t("intakeProgress")}</h2><p class="sub">${t("intakeSub")}</p></div><b style="color:var(--teal);font-size:10px">75%</b></div>
        <div class="progress">
          ${progressStep("✓","consent","completed",true)}
          <div class="progress-line done"></div>
          ${progressStep("♙","personalInfo","completed",true)}
          <div class="progress-line done"></div>
          ${progressStep("◉","medicalHistory","inProgress",true)}
          <div class="progress-line done"></div>
          ${progressStep("▤","documents","completed",true)}
          <div class="progress-line"></div>
          ${progressStep("✓","reviewSubmit","pending",false)}
        </div>
        <div class="progress-footer"><span><b>75%</b> ${t("completed")}</span><button class="btn secondary" id="continueIntake">${t("continueIntake")}</button></div>
      </section>

      <section class="card">
        <div class="card-head"><div><h2>${t("todaysAppointment")}</h2></div><button class="link-btn" data-route="appointments">${t("viewAll")}</button></div>
        <div class="appointment">
          <div class="time-box"><strong>10:30</strong><span>${t("am")}</span></div>
          <div class="doctor-info"><strong>${t("doctorName")}</strong><span>${t("doctorRole")}</span><span>${t("doctorRoom")}</span></div>
          <span class="status">${t("confirmed")}</span>
        </div>
        <div class="location">⌖ ${t("hospital")}<br><small>${t("building")}</small></div>
        <div class="reminder"><span>♧</span><span>${t("reminder")}</span><button class="btn secondary" data-route="appointments">${t("viewDetails")}</button></div>
      </section>
    </div>

    <div class="grid">
      <section class="card">
        <div class="card-head"><h2>${t("recentDocs")}</h2><button class="link-btn" data-route="records">${t("viewAll")}</button></div>
        <div class="doc-list">
          ${docRow("▤",t("docPrescription"),t("doctorShort"))}
          ${docRow("▥",t("docLab"),t("diagnostics"))}
          ${docRow("▤",t("docDischarge"),t("dischargeDate"))}
        </div>
        <button class="btn secondary center-btn" id="dashboardUpload">＋ ${t("uploadMore")}</button>
      </section>

      <section class="card">
        <div class="card-head"><div><h2>${t("historyCalendar")}</h2><p class="sub">${t("calendarLegend")}</p></div></div>
        ${calendarMarkup()}
      </section>
    </div>

    <section class="quick">
      <h2>${t("quickAccess")}</h2>
      <div class="quick-grid">
        <button class="quick-card" data-route="appointments">▦<b>${t("bookAppointment")}</b></button>
        <button class="quick-card" data-route="records">♟<b>${t("checkHistory")}</b></button>
        <button class="quick-card" id="quickUpload">↑<b>${t("uploadDocuments")}</b></button>
        <button class="quick-card" data-route="records">↓<b>${t("downloadReports")}</b></button>
        <button class="quick-card" data-route="summary">♡<b>${t("healthSummary")}</b></button>
        <button class="quick-card" id="quickAI">◉<b>${t("talkAssistant")}</b></button>
      </div>
    </section>
  </div>`;
  bindPage();
}

function progressStep(icon, label, sub, done){
  return `<div class="progress-step"><i class="${done?'done':''}">${icon}</i><b>${t(label)}</b><small>${t(sub)}</small></div>`;
}
function docRow(icon,title,sub){
  return `<div class="doc-row"><span class="file-icon">${icon}</span><div class="doc-main"><b>${title}</b><small>${sub}</small></div><span class="extracted">${t("extracted")}</span></div>`;
}

function calendarMarkup(){
  const first = new Date(state.year,state.month,1).getDay();
  const total = new Date(state.year,state.month+1,0).getDate();
  const prevTotal = new Date(state.year,state.month,0).getDate();
  const events = [13,18,20,22,24];
  let cells = "";
  for(let i=first-1;i>=0;i--) cells += `<button class="muted" disabled>${prevTotal-i}</button>`;
  for(let d=1;d<=total;d++){
    const cls = events.includes(d) ? "event " : "";
    const selected = d===state.selectedDate ? "selected" : "";
    cells += `<button class="${cls}${selected}" data-date="${d}">${d}</button>`;
  }
  while(cells.split("<button").length-1 < 42){
    const count = cells.split("<button").length-1;
    cells += `<button class="muted" disabled>${count-total-first+1}</button>`;
  }
  const monthName = new Date(state.year,state.month,1).toLocaleString(state.language==="hi"?"hi-IN":"en-US",{month:"long"});
  return `<div class="calendar-layout">
    <div>
      <div class="month-row">
        <button id="prevMonth" aria-label="Previous month" data-i18n-aria="prevMonth">‹</button>
        <b>${monthName} ${state.year}</b>
        <button id="nextMonth" aria-label="Next month" data-i18n-aria="nextMonth">›</button>
        <button class="today-btn" id="todayCalendar">${t("today")}</button>
      </div>
      <div class="weekdays"><span>${t("sun")}</span><span>${t("mon")}</span><span>${t("tue")}</span><span>${t("wed")}</span><span>${t("thu")}</span><span>${t("fri")}</span><span>${t("sat")}</span></div>
      <div class="days">${cells}</div>
    </div>
    <div class="timeline">
      <strong>${state.selectedDate} ${monthName} ${state.year}</strong>
      ${timelineForDate()}
      <button class="btn secondary" data-route="records">${t("viewHistory")}</button>
    </div>
  </div>`;
}

function timelineForDate(){
  if(state.selectedDate===22) return `
    <div class="timeline-item">${t("appointmentTime")} — ${t("consultation")}<small>${t("doctorName")}</small></div>
    <div class="timeline-item">11:15 ${t("am")} — ${t("labReport")}<small>${t("diagnostics")}</small></div>
    <div class="timeline-item">11:45 ${t("am")} — ${t("prescription")}<small>${t("doctorShort")}</small></div>`;
  if([13,18,20,24].includes(state.selectedDate)) return `<div class="timeline-item">${t("recordActivity")}<small>${t("tapAnother")}</small></div>`;
  return `<div class="timeline-item">${t("noActivity")}<small>${t("futureRecords")}</small></div>`;
}

function renderAppointments(){
  page.innerHTML = `<div class="view">
    ${routeTitle("appointmentsTitle","appointmentsSub")}
    <div class="big-card-grid">
      <div class="info-card"><h3>${t("upcomingTitle")}</h3><p>${t("appointmentDate")} · ${t("appointmentTime")}<br>${t("doctorName")} · ${t("doctorRole")}<br>${t("hospital")} · ${t("doctorRoom")}</p><button class="btn secondary" style="margin-top:12px" id="appointmentDetails">${t("viewDetails")}</button></div>
      <div class="info-card"><h3>${t("bookNew")}</h3><p>${t("bookingDescription")}</p><button class="btn primary" style="margin-top:12px" id="bookAppointment">${t("bookNew")}</button></div>
      <div class="info-card"><h3>${t("historyTitle")}</h3><p>${t("appointmentHistory1")}<br>${t("appointmentHistory2")}<br>${t("appointmentHistory3")}</p></div>
    </div>
  </div>`;
  bindPage();
}
function renderRecords(){
  page.innerHTML = `<div class="view">
    ${routeTitle("recordsTitle","recordsSub")}
    <div class="route-actions" style="margin-bottom:12px"><button class="btn primary" id="recordsUpload">↑ ${t("uploadNew")}</button></div>
    <div class="card">
      <div class="doc-list">
        ${docRow("▤",t("docPrescription"),t("doctorShort"))}
        ${docRow("▥",t("docLab"),t("diagnostics"))}
        ${docRow("▤",t("docDischarge")+" – "+t("dischargeDate"),t("hospital"))}
        ${docRow("▥",t("docCBC"),t("diagnostics"))}
      </div>
    </div>
  </div>`;
  bindPage();
}
function renderSummary(){
  let summary = null;

  try {
    summary = JSON.parse(
      localStorage.getItem("mk_clinical_summary") || "null"
    );
  } catch (error) {
    console.error("Unable to read clinical summary:", error);
  }

  const data = summary?.summary_data || {};

  const symptoms = Array.isArray(data.symptoms)
    ? data.symptoms
    : [];

  const presentSymptoms = symptoms
    .filter(item => item.status === "present")
    .map(item => {
      const duration = item.duration
        ? ` (${item.duration})`
        : "";

      return `${item.name}${duration}`;
    })
    .join(", ");

  const chiefComplaint =
    data.chief_complaint?.text ||
    data.chief_complaint?.description ||
    presentSymptoms ||
    "Not recorded";

  const hpi =
    data.conversation_summary ||
    "Not recorded";

  const pastHistory =
    data.medical_history &&
    Object.keys(data.medical_history).length
      ? JSON.stringify(data.medical_history)
      : "No medical history recorded.";

  const medications =
    Array.isArray(data.medications) && data.medications.length
      ? data.medications
          .map(item => {
            if (typeof item === "string") return item;
            return item.name || JSON.stringify(item);
          })
          .join(", ")
      : "No medications recorded.";

  const allergies =
    Array.isArray(data.allergies) && data.allergies.length
      ? data.allergies
          .map(item => {
            if (typeof item === "string") return item;
            return item.name || JSON.stringify(item);
          })
          .join(", ")
      : t("noKnown");

  const familyHistory =
    Array.isArray(data.family_history) && data.family_history.length
      ? data.family_history
          .map(item => {
            if (typeof item === "string") return item;
            return item.name || JSON.stringify(item);
          })
          .join(", ")
      : "No family history recorded.";

  const redFlags =
    Array.isArray(summary?.red_flags) && summary.red_flags.length
      ? summary.red_flags.join(", ")
      : "No red flags identified.";

  const ros =
    presentSymptoms ||
    "No additional symptoms recorded.";

  page.innerHTML = `
    <div class="view">
      ${routeTitle("summaryTitle","summarySub")}

      <div class="route-actions" style="margin-bottom:12px">
        <button class="btn secondary" id="printSummary">
          ⎙ ${t("printSummary")}
        </button>

        <button class="btn primary" id="editSummary">
          ${t("editSummary")}
        </button>
      </div>

      <div class="summary-box">
        ${summaryRow("chiefComplaint", esc(chiefComplaint))}
        ${summaryRow("hpi", esc(hpi))}
        ${summaryRow("pastHistory", esc(pastHistory))}
        ${summaryRow(
          "medicines",
          esc(`${medications}. ${allergies}`)
        )}
        ${summaryRow("family", esc(familyHistory))}
        ${summaryRow("ros", esc(ros))}

        <div class="summary-row">
          <b>Safety / Red Flags</b>
          <span>${esc(redFlags)}</span>
        </div>

        <div class="summary-row">
          <b>Severity</b>
          <span>${esc(summary?.severity || "Not recorded")}</span>
        </div>
      </div>
    </div>
  `;

  bindPage();
}
function summaryRow(label,value){return `<div class="summary-row"><b>${t(label)}</b><span>${value}</span></div>`}

function renderHelp(){
  page.innerHTML = `<div class="view">${routeTitle("helpTitle","helpSub")}
    <div class="help-grid">
      <div class="info-card"><h3>${t("voiceHelp")}</h3><p>${t("voiceHelpText")}</p><button class="btn primary" id="helpVoice" style="margin-top:12px">${t("startVoice")}</button></div>
      <div class="info-card"><h3>${t("privacyHelp")}</h3><p>${t("privacyHelpText")}</p><button class="btn secondary" id="helpPrivacy" style="margin-top:12px">${t("settings")}</button></div>
    </div>
  </div>`;
  bindPage();
}
function renderTips(){
  page.innerHTML = `<div class="view">${routeTitle("tipsTitle","tipsSub")}
    <div class="tips-grid">
      <div class="tip"><div class="tip-icon">◒</div><h3>${t("hydration")}</h3><p>${t("hydrationText")}</p></div>
      <div class="tip"><div class="tip-icon">▤</div><h3>${t("medicinesTip")}</h3><p>${t("medicinesText")}</p></div>
      <div class="tip"><div class="tip-icon">!</div><h3>${t("emergency")}</h3><p>${t("emergencyText")}</p></div>
    </div>
  </div>`;
  bindPage();
}
function renderSettings(){
  page.innerHTML = `<div class="view">${routeTitle("settingsTitle","settingsSub")}
    <div class="settings-list">
      ${settingRow("voiceToggle","voiceToggleText",true,"voiceSetting")}
      ${settingRow("allowConsent","allowConsentText",true,"consentSetting")}
      ${settingRow("notifications","notificationsText",true,"notificationSetting")}
      ${settingRow("privacy","privacyText",false,"privacySetting")}
      <div class="setting"><div><b>${t("languageLabel")}</b><small>${t("languageOptions")}</small></div><button class="btn secondary" id="settingsLanguage">${state.language==="en"?t("english"):t("hindi")}</button></div>
    </div>
  </div>`;
  bindPage();
}
function settingRow(title,sub,on,id){
  return `<div class="setting"><div><b>${t(title)}</b><small>${t(sub)}</small></div><button class="switch ${on?'on':''}" id="${id}" aria-label="${t(title)}"></button></div>`;
}

function render(){
  applyStaticTranslations();
  document.querySelectorAll(".nav-item").forEach(b=>b.classList.toggle("active",b.dataset.route===state.route));
  if(state.route==="dashboard") renderDashboard();
  else if(state.route==="appointments") renderAppointments();
  else if(state.route==="records") renderRecords();
  else if(state.route==="summary") renderSummary();
  else if(state.route==="help") renderHelp();
  else if(state.route==="tips") renderTips();
  else if(state.route==="settings") renderSettings();
  else if(state.route==="intake"){ renderDashboard(); setTimeout(()=>openModal("intakeModal"),0); }
  window.scrollTo({top:0,behavior:"smooth"});
}

function bindPage(){
  document.querySelectorAll("[data-route]").forEach(el=>{
    el.addEventListener("click",()=>{
      state.route=el.dataset.route;
      document.getElementById("sidebar").classList.remove("open");
      render();
    });
  });
  document.getElementById("heroStart")?.addEventListener("click",()=>openModal("intakeModal"));
  document.getElementById("continueIntake")?.addEventListener("click",()=>openModal("intakeModal"));
  document.getElementById("dashboardUpload")?.addEventListener("click",()=>openModal("uploadModal"));
  document.getElementById("quickUpload")?.addEventListener("click",()=>openModal("uploadModal"));
  document.getElementById("quickAI")?.addEventListener("click",()=>openModal("intakeModal"));
  document.getElementById("welcomeSpeak")?.addEventListener("click",speakWelcome);

  document.getElementById("prevMonth")?.addEventListener("click",()=>{
    state.month--; if(state.month<0){state.month=11;state.year--;} state.selectedDate=1; render();
  });
  document.getElementById("nextMonth")?.addEventListener("click",()=>{
    state.month++; if(state.month>11){state.month=0;state.year++;} state.selectedDate=1; render();
  });
  document.getElementById("todayCalendar")?.addEventListener("click",()=>{
    state.year=2026; state.month=4; state.selectedDate=22; render();
  });
  document.querySelectorAll(".days button[data-date]").forEach(b=>b.addEventListener("click",()=>{
    state.selectedDate=Number(b.dataset.date); render();
  }));

  document.getElementById("recordsUpload")?.addEventListener("click",()=>openModal("uploadModal"));
  document.getElementById("appointmentDetails")?.addEventListener("click",()=>toast(t("appointmentConfirmed")));
  document.getElementById("appointmentForm")?.addEventListener("submit",handleAppointmentSubmit);
  document.getElementById("bookAppointment")?.addEventListener("click",()=>openAppointmentModal());
  document.getElementById("printSummary")?.addEventListener("click",()=>window.print());
  document.getElementById("editSummary")?.addEventListener("click",()=>toast(t("summaryEditable")));
  document.getElementById("helpVoice")?.addEventListener("click",()=>openModal("intakeModal"));
  document.getElementById("helpPrivacy")?.addEventListener("click",()=>{state.route="settings";render();});
  document.getElementById("settingsLanguage")?.addEventListener("click",toggleLanguage);
  ["voiceSetting","consentSetting","notificationSetting","privacySetting"].forEach(id=>{
    document.getElementById(id)?.addEventListener("click",e=>e.currentTarget.classList.toggle("on"));
  });
}

function openAppointmentModal(){
  const dateInput=document.getElementById("appointmentDateInput");
  if(dateInput && !dateInput.value){
    const d=new Date();
    d.setDate(d.getDate()+1);
    dateInput.value=d.toISOString().slice(0,10);
    dateInput.min=new Date().toISOString().slice(0,10);
  }
  applyStaticTranslations();
  openModal("appointmentModal");
}

function handleAppointmentSubmit(e){
  e.preventDefault();
  const form=e.currentTarget;
  const reason=document.getElementById("appointmentReason");
  if(!form.checkValidity()){
    form.reportValidity();
    toast(t("bookingValidation"));
    return;
  }
  if(!reason.value.trim()){
    reason.focus();
    toast(t("bookingReasonValidation"));
    return;
  }
  closeModal("appointmentModal");
  form.reset();
  toast(t("bookingSuccess"));
}

function speakWelcome(){
  if(!("speechSynthesis" in window)){
    toast(t("voiceUnsupported"));
    return;
  }
  speechSynthesis.cancel();
  const utterance=new SpeechSynthesisUtterance(
    state.language==="en"
      ? "Hi, welcome to MediKiosk. I'm your AI Health Assistant. I'll help you record your medical history and prepare a summary for your doctor."
      : "नमस्ते, MediKiosk में आपका स्वागत है। मैं आपका AI स्वास्थ्य सहायक हूँ। मैं आपकी मेडिकल हिस्ट्री रिकॉर्ड करने और डॉक्टर के लिए सारांश तैयार करने में मदद करूंगा।"
  );
  utterance.lang=state.language==="en"?"en-IN":"hi-IN";
  utterance.rate=.9;
  speechSynthesis.speak(utterance);
}

function toggleLanguage(){
  state.language=state.language==="en"?"hi":"en";
  document.documentElement.lang=state.language;
  document.getElementById("languageLabel").textContent=state.language==="en"?"English":"हिंदी";
  render();
  toast(state.language==="en"?"Language changed to English":"भाषा हिंदी में बदल दी गई");
  applyStaticTranslations();
}
document.getElementById("languageButton").addEventListener("click",toggleLanguage);
document.getElementById("profileButton").addEventListener("click",()=>{ applyStaticTranslations(); openModal("profileModal"); });
document.getElementById("logoutButton").addEventListener("click",()=>{ closeModal("profileModal"); toast(t("logoutMessage")); });
document.getElementById("mobileMenu").addEventListener("click",()=>document.getElementById("sidebar").classList.toggle("open"));

document.querySelectorAll(".nav-item").forEach(el=>el.addEventListener("click",()=>{
  state.route=el.dataset.route;
  document.getElementById("sidebar").classList.remove("open");
  render();
}));

document.querySelectorAll("[data-close]").forEach(el=>el.addEventListener("click",()=>closeModal(el.dataset.close)));
document.querySelectorAll(".modal").forEach(m=>m.addEventListener("click",e=>{if(e.target===m)m.classList.add("hidden");}));
document.addEventListener("keydown",e=>{if(e.key==="Escape")document.querySelectorAll(".modal").forEach(m=>m.classList.add("hidden"));});

document.querySelectorAll(".chip").forEach(chip=>chip.addEventListener("click",()=>{
  document.getElementById("speechText").value=state.language==="en" ? chip.dataset.answerEn : chip.dataset.answerHi;
}));

// Voice recognition
if("SpeechRecognition" in window || "webkitSpeechRecognition" in window){
  const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition;
  state.recognition=new Recognition();
  state.recognition.continuous=true;
  state.recognition.interimResults=true;
  state.recognition.onstart=()=>document.getElementById("voiceState").innerHTML="● "+t("readyListening")+"…";
  state.recognition.onresult=e=>{
    let text="";
    for(let i=e.resultIndex;i<e.results.length;i++) text+=e.results[i][0].transcript;
    document.getElementById("speechText").value=text;
  };
  state.recognition.onend=()=>document.getElementById("voiceState").innerHTML="● "+t("readyListening");
}
document.getElementById("startVoice").addEventListener("click",()=>{
  if(!state.recognition){
    toast(t("browserVoice"));
    return;
  }
  state.recognition.lang=state.language==="en"?"en-IN":"hi-IN";
  try{state.recognition.start();}catch(e){}
});
// =========================
// MediKiosk backend AI intake
// =========================

async function ensureHistorySession() {
  let sessionId = localStorage.getItem("mk_session_id");

  if (sessionId) {
    return sessionId;
  }

  const language = state.language === "hi" ? "hi-IN" : "en-IN";

  const session = await api("/history/sessions", {
    method: "POST",
    body: {
      language: language
    }
  });

  sessionId = session.id;

  localStorage.setItem("mk_session_id", sessionId);

  return sessionId;
}

async function processClinicalAnswer(text, inputMode) {
  const sessionId = await ensureHistorySession();

  const language = state.language === "hi" ? "hi-IN" : "en-IN";

  return await api("/ai/process", {
    method: "POST",
    body: {
      session_id: sessionId,
      response: text,
      language: language,
      input_mode: inputMode || "text"
    }
  });
}

document.getElementById("stopVoice").addEventListener("click", () => {
  state.recognition?.stop();
});

document.getElementById("saveIntake").addEventListener("click", async () => {
  const speechText = document.getElementById("speechText");
  const text = speechText.value.trim();

  if (!text) {
    toast(t("responseRequired"));
    return;
  }

  const saveButton = document.getElementById("saveIntake");

  try {
    saveButton.disabled = true;

    /*
      The browser SpeechRecognition writes into the same textarea.
      For now we send the answer as text because the patient may
      also type or edit the recognized answer before submitting.
    */
    const result = await processClinicalAnswer(text, "text");

    console.log("MediKiosk AI response:", result);

    /*
      There is no separate AI-question element in the original HTML.
      Therefore use the existing voice-state area to show the next question.
    */
    if (result.next_question) {
      speechText.value = "";

      const voiceState = document.getElementById("voiceState");

      if (voiceState) {
        voiceState.textContent = result.next_question;
      }

      toast(
        state.language === "hi"
          ? "अगला क्लिनिकल प्रश्न तैयार है।"
          : "Next clinical question is ready."
      );
    }  else if (result.status === "done" || result.status === "completed") {
      speechText.value = "";

      const voiceState = document.getElementById("voiceState");

      if (voiceState) {
        voiceState.textContent =
          state.language === "hi"
            ? "आपकी क्लिनिकल जानकारी पूरी हो गई है।"
            : "Your clinical intake is complete.";
      }

      toast(
        state.language === "hi"
          ? "क्लिनिकल जानकारी पूरी हो गई।"
          : "Clinical intake completed."
      );
    }

  } catch (error) {
    console.error("AI intake error:", error);

    if (
      error.message &&
      error.message.toLowerCase().includes("consent")
    ) {
      toast(
        state.language === "hi"
          ? "AI प्रोसेसिंग के लिए आवश्यक सहमति पूरी करें।"
          : "Required consent is needed before AI processing."
      );
    } else {
      toast(
        error.message ||
        (
          state.language === "hi"
            ? "उत्तर प्रोसेस नहीं हो सका।"
            : "Unable to process your response."
        )
      );
    }
  } finally {
    saveButton.disabled = false;
  }
});

// =========================
// MediKiosk backend documents
// =========================

document.getElementById("fileInput").addEventListener("change", e => {
  state.uploadedFiles = [...e.target.files];

  document.getElementById("selectedFiles").innerHTML =
    state.uploadedFiles.length
      ? state.uploadedFiles.map(f => `✓ ${esc(f.name)}`).join("<br>")
      : "";
});

document.getElementById("addFiles").addEventListener("click", async () => {
  if (!state.uploadedFiles.length) {
    toast(t("chooseAtLeast"));
    return;
  }

  const sessionId = localStorage.getItem("mk_session_id");

  if (!sessionId) {
    toast(
      state.language === "hi"
        ? "पहले क्लिनिकल जानकारी शुरू करें।"
        : "Please start the clinical intake first."
    );
    return;
  }

  const filesToUpload = [...state.uploadedFiles];
  const addButton = document.getElementById("addFiles");

  try {
    addButton.disabled = true;

    for (const file of filesToUpload) {
      const formData = new FormData();

      formData.append("file", file);
      formData.append("session_id", sessionId);

      const result = await api("/documents/upload", {
        method: "POST",
        body: formData,
        isForm: true
      });

      console.log("MediKiosk document uploaded:", result);
    }
await api(`/summary/${sessionId}/generate`, {
  method: "POST"
});

await loadClinicalSummary();
    closeModal("uploadModal");

    toast(
      state.language === "hi"
        ? `${filesToUpload.length} दस्तावेज़ सफलतापूर्वक अपलोड किए गए।`
        : `${filesToUpload.length} document(s) uploaded successfully.`
    );

    state.uploadedFiles = [];
    document.getElementById("fileInput").value = "";
    document.getElementById("selectedFiles").innerHTML = "";

    // Refresh the clinical summary after document processing.
    await loadClinicalSummary();

  } catch (error) {
    console.error("Document upload error:", error);

    toast(
      error.message ||
      (
        state.language === "hi"
          ? "दस्तावेज़ अपलोड नहीं हो सका।"
          : "Document upload failed."
      )
    );

  } finally {
    addButton.disabled = false;
  }
});
// =========================
// MediKiosk clinical summary
// =========================

async function loadClinicalSummary() {
  const sessionId = localStorage.getItem("mk_session_id");

  if (!sessionId) {
    console.log("No MediKiosk session available for summary.");
    return null;
  }

  try {
    const summary = await api(`/summary/${sessionId}`);

    console.log("MediKiosk clinical summary:", summary);

    localStorage.setItem(
      "mk_clinical_summary",
      JSON.stringify(summary)
    );

    return summary;
  } catch (error) {
    console.log("Clinical summary not available yet:", error.message);
    return null;
  }
}
render();
applyRegisteredProfile();

loadClinicalSummary();
