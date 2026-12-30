from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from streamlit.components.v1 import html

from database import (
    create_table,
    get_all_complaints,
    get_complaint_by_id,
    get_overdue_complaints,
    save_complaint,
    update_complaint_status,
)

senior_voice_component = components.declare_component(
    "civicflow_senior_voice",
    path=str(Path(__file__).resolve().parent / "senior_voice_component"),
)


CATEGORIES = [
    "Garbage and Sanitation",
    "Roads and Potholes",
    "Streetlights and Electricity",
    "Water Leakage",
    "Drainage and Flooding",
    "Other Public Issue",
]

DEPARTMENT_MAP = {
    "Garbage and Sanitation": "Municipal Sanitation Department",
    "Roads and Potholes": "Public Works Department (PWD)",
    "Streetlights and Electricity": "Electricity Department",
    "Water Leakage": "Water Supply Department",
    "Drainage and Flooding": "Drainage Department",
    "Other Public Issue": "Municipal Administration Department",
}


def classify_complaint(description):
    text = description.lower()
    rules = [
        ("Garbage and Sanitation", (
            "garbage", "trash", "waste", "rubbish", "dustbin",
            "litter", "dump", "dirty area",
            "kachra", "kooda", "kuda", "gandagi", "safai",
            "कचरा", "कूड़ा", "कूड़ा", "गंदगी", "कूड़ेदान", "सफाई",
        )),
        ("Roads and Potholes", (
            "pothole", "broken road", "damaged road",
            "road damage", "road is damaged",
            "sadak", "sarak", "rasta", "raasta", "gaddha",
            "khadda", "सड़क", "रास्ता", "गड्ढा", "खड्डा",
        )),
        ("Streetlights and Electricity", (
            "streetlight", "street light", "street lamp",
            "electricity", "power cut", "no electricity",
            "bijli", "bijlee", "electric pole", "power pole",
            "khamba", "khambha", "taar", "transformer", "light nahi",
            "light nhi", "light band", "light kharab",
            "बिजली", "विद्युत", "खंभा", "खम्बा", "तार",
            "करंट", "ट्रांसफॉर्मर", "स्ट्रीट लाइट", "बत्ती",
            "लाइट", "बिजली गुल",
        )),
        ("Drainage and Flooding", (
            "drainage", "flood", "blocked drain", "waterlogging",
            "overflowing drain", "drain is blocked",
            "naali", "nali", "nala", "gutter", "sewer",
            "paani bhar", "pani bhar", "jal jamav",
            "नाली", "नाला", "गटर", "सीवर", "जलभराव",
            "जल जमाव", "पानी भर", "नाली जाम", "बाढ़",
        )),
        ("Water Leakage", (
            "water leak", "pipe leak", "water leakage",
            "water pipe", "burst pipe", "leaking pipe",
            "paani leak", "pani leak", "nal leak", "pipe toot",
            "paani nahi aa", "pani nahi aa", "water supply",
            "पानी की पाइप", "पाइप लीक", "पाइप टूट", "पानी लीक",
            "नल लीक", "पानी नहीं आ", "पानी की सप्लाई", "रिसाव",
        )),
    ]

    for category, keywords in rules:
        if any(keyword in text for keyword in keywords):
            return category
    return "Other Public Issue"


def recommend_department(category):
    return DEPARTMENT_MAP.get(category, DEPARTMENT_MAP["Other Public Issue"])


def detect_priority(description):
    text = description.lower()
    high_keywords = (
        "major flood", "major flooding", "burst pipe", "severe flooding",
        "dangerous road", "overflowing sewage", "emergency",
        "electric pole fell", "fallen electric pole", "power pole fell",
        "khamba gir", "khambha gir", "bijli ka khamba",
        "खंभा गिर", "खम्बा गिर", "बिजली का पोल गिर", "तार गिर",
    )
    medium_keywords = (
        "water leakage", "water leak", "blocked drain", "pothole",
        "streetlight not working", "pipe leak",
    )

    if any(keyword in text for keyword in high_keywords):
        return "High"
    if any(keyword in text for keyword in medium_keywords):
        return "Medium"
    return "Low"


def complaint_rows(complaints):
    return [
        {
            "Complaint ID": row["complaint_id"],
            "Name": row["name"],
            "Location": row["location"],
            "Category": row["category"],
            "Description": row["description"],
            "Status": row["status"],
            "Priority": row["priority"],
            "Created At": row["created_at"],
        }
        for row in complaints
    ]


st.set_page_config(
    page_title="CivicFlow AI",
    page_icon="🏙️",
    layout="wide",
)

create_table()

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {
        background-color: var(--secondary-background-color, #f6f8fa);
        border: 1px solid rgba(128, 128, 128, 0.25);
        border-radius: 12px;
        padding: 16px;
        color: var(--text-color, #1f2937);
    }
    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"],
    [data-testid="stMetricDelta"] {
        color: var(--text-color, #1f2937) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🏙️ CivicFlow AI")
st.caption("Agentic AI for Citizen Complaint Resolution")

register_tab, senior_tab, dashboard_tab, track_tab, future_tab = st.tabs([
    "📝 Register Complaint",
    "🎙️ Senior Citizen Voice",
    "📊 Admin Dashboard",
    "🔍 Track Complaint",
    "🚀 Future Scope",
])

with register_tab:
    st.subheader("Report a civic issue")
    st.write(
        "Fill in the complaint details. Category and priority will be "
        "detected automatically."
    )

    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Your name")
    with col2:
        location = st.text_input("Complaint location")

    st.caption(
        "You can enter an address manually or optionally attach your current GPS coordinates."
    )
    html(
        """
        <div style="font-family:sans-serif; padding:6px 0;">
            <button id="use-current-location"
                    style="padding:9px 14px; border-radius:8px;
                           border:0; background:#1769aa; color:white;
                           cursor:pointer; font-weight:600;">
                📍 Use Current Location
            </button>
            <span id="location-status"
                  role="status" aria-live="polite"
                  style="margin-left:10px; color:#555;"></span>
        </div>
        <script>
        const locationButton =
            document.getElementById("use-current-location");
        const locationStatus = document.getElementById("location-status");

        locationButton.addEventListener("click", function () {
            if (!navigator.geolocation) {
                locationStatus.textContent =
                    "Location is not supported by this browser. Enter it manually.";
                return;
            }

            locationButton.disabled = true;
            locationStatus.textContent =
                "Requesting location permission...";

            navigator.geolocation.getCurrentPosition(
                function (position) {
                    const input =
                        window.parent.document.querySelector(
                            'input[aria-label="Complaint location"]'
                        );
                    if (!input) {
                        locationStatus.textContent =
                            "Could not find the location field. Enter it manually.";
                        locationButton.disabled = false;
                        return;
                    }

                    const latitude = position.coords.latitude.toFixed(6);
                    const longitude = position.coords.longitude.toFixed(6);
                    const setter = Object.getOwnPropertyDescriptor(
                        window.parent.HTMLInputElement.prototype, "value"
                    ).set;
                    setter.call(input, "GPS: " + latitude + ", " + longitude);
                    input.dispatchEvent(new Event("input", { bubbles: true }));
                    locationStatus.textContent =
                        "GPS coordinates added. You can edit the location field.";
                    locationButton.disabled = false;
                },
                function (error) {
                    if (error.code === 1) {
                        locationStatus.textContent =
                            "Location permission denied. Enter the location manually.";
                    } else if (error.code === 2) {
                        locationStatus.textContent =
                            "Current location unavailable. Try again or enter it manually.";
                    } else {
                        locationStatus.textContent =
                            "Location request timed out. Try again or enter it manually.";
                    }
                    locationButton.disabled = false;
                },
                {
                    enableHighAccuracy: true,
                    timeout: 10000,
                    maximumAge: 60000
                }
            );
        });
        </script>
        """,
        height=60,
    )

    st.markdown("#### 🎙️ Voice complaint")
    st.caption(
        "Use a microphone to speak the complaint. "
        "After speaking, review the text below and submit."
    )

    html(
        """
        <div style="font-family:sans-serif; padding:10px 0 6px 0;">
            <label for="voice-language"><b>Speak in:</b></label>
            <select id="voice-language"
                    style="padding:7px; border-radius:8px; margin:0 8px;">
                <option value="en-IN">English (India)</option>
                <option value="hi-IN">Hindi (India)</option>
            </select>
            <button id="voice-button"
                    style="padding:8px 14px; border-radius:8px;
                           border:none; background:#ff4b4b; color:white;
                           cursor:pointer; font-weight:600;">
                Start speaking
            </button>
            <span id="voice-status"
                  style="margin-left:10px; color:#555;"></span>
        </div>
        <script>
        const SpeechRecognition =
            window.SpeechRecognition || window.webkitSpeechRecognition;
        const button = document.getElementById("voice-button");
        const statusText = document.getElementById("voice-status");

        if (!SpeechRecognition) {
            statusText.textContent =
                "Voice input is not supported by this browser.";
            button.disabled = true;
        } else {
            const recognition = new SpeechRecognition();
            recognition.continuous = true;
            recognition.interimResults = true;

            let isListening = false;
            let finalTranscript = "";

            function findComplaintTextarea() {
                const textareas =
                    window.parent.document.querySelectorAll("textarea");
                for (const textarea of textareas) {
                    if (
                        textarea.getAttribute("aria-label") &&
                        textarea.getAttribute("aria-label").includes("Describe")
                    ) return textarea;
                }
                return window.parent.document.querySelector("textarea");
            }

            function writeToComplaintText(text) {
                const textarea = findComplaintTextarea();
                if (!textarea) return;

                const setter = Object.getOwnPropertyDescriptor(
                    window.parent.HTMLTextAreaElement.prototype, "value"
                ).set;
                setter.call(textarea, text);
                textarea.dispatchEvent(new Event("input", { bubbles: true }));
            }

            button.onclick = () => {
                if (isListening) {
                    recognition.stop();
                    return;
                }

                recognition.lang =
                    document.getElementById("voice-language").value;
                finalTranscript = "";
                statusText.textContent = "Listening...";
                button.textContent = "Stop speaking";
                isListening = true;
                recognition.start();
            };

            recognition.onresult = (event) => {
                let interimTranscript = "";
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    if (event.results[i].isFinal) {
                        finalTranscript += event.results[i][0].transcript + " ";
                    } else {
                        interimTranscript += event.results[i][0].transcript;
                    }
                }
                writeToComplaintText(
                    (finalTranscript + interimTranscript).trim()
                );
            };

            recognition.onerror = (event) => {
                statusText.textContent =
                    "Voice error: " + event.error + ". Please try again.";
            };

            recognition.onend = () => {
                isListening = false;
                button.textContent = "Start speaking";
                statusText.textContent =
                    "Voice entry finished. Review the text below.";
            };
        }
        </script>
        """,
        height=70,
    )

    description = st.text_area(
        "Describe the complaint",
        height=130,
        placeholder="Example: A burst water pipe is flooding the street near Gandhi Nagar...",
    )

    detected_category = classify_complaint(description)
    detected_priority = detect_priority(description)
    category_index = CATEGORIES.index(detected_category)

    category = st.selectbox(
        "Confirm or change category",
        CATEGORIES,
        index=category_index,
    )

    m1, m2 = st.columns(2)
    m1.info(f"🤖 Detected category: **{detected_category}**")
    m2.info(f"⚡ Detected priority: **{detected_priority}**")
    st.success(
        f"🏢 Recommended department: **{recommend_department(category)}**"
    )

    if st.button(
        "Submit Complaint",
        type="primary",
        use_container_width=True,
    ):
        missing_fields = []
        if not name.strip():
            missing_fields.append("name")
        if not location.strip():
            missing_fields.append("location")
        if not description.strip():
            missing_fields.append("description")

        if missing_fields:
            st.warning(
                "Please fill in: " + ", ".join(missing_fields) + "."
            )
        else:
            complaint_id = save_complaint(
                name,
                location,
                category,
                description,
                detected_priority,
            )
            st.success("Complaint submitted successfully!")
            st.code(complaint_id, language=None)
            st.caption("Save this Complaint ID to track your request.")

with senior_tab:
    st.subheader("Voice-only complaint for senior citizens")
    st.write(
        "No typing is needed. The app will ask for your name, location, "
        "and complaint, read everything back, and submit only after you say yes."
    )

    if "senior_voice_component_version" not in st.session_state:
        st.session_state["senior_voice_component_version"] = 0

    voice_result = senior_voice_component(
        key=(
            "senior_voice_"
            + str(st.session_state["senior_voice_component_version"])
        ),
        default=None,
    )

    if isinstance(voice_result, dict) and voice_result.get("confirmed"):
        if voice_result.get("submission_id"):
            name = str(voice_result.get("name", "")).strip()
            location = str(voice_result.get("location", "")).strip()
            description = str(voice_result.get("description", "")).strip()

            if name and location and description:
                complaint_category = classify_complaint(description)
                complaint_priority = detect_priority(description)
                complaint_id = save_complaint(
                    name,
                    location,
                    complaint_category,
                    description,
                    complaint_priority,
                )
                st.session_state["senior_voice_last_complaint_id"] = complaint_id
                st.session_state["senior_voice_component_version"] += 1
                st.rerun()
            else:
                st.error(
                    "Some voice details were missing, so the complaint was not submitted. Please try again."
                )

    last_voice_complaint_id = st.session_state.get(
        "senior_voice_last_complaint_id"
    )
    if last_voice_complaint_id:
        st.success("Complaint submitted successfully.")
        st.write("Your Complaint ID:")
        st.code(last_voice_complaint_id, language=None)
        st.caption("Keep this ID to track the complaint later.")

with dashboard_tab:
    complaints = get_all_complaints()
    overdue_complaints = get_overdue_complaints()

    st.subheader("Complaint overview")

    total = len(complaints)
    pending = sum(
        str(row["status"]).strip().lower() == "pending"
        for row in complaints
    )
    in_progress = sum(
        str(row["status"]).strip().lower() == "in progress"
        for row in complaints
    )
    resolved = sum(
        str(row["status"]).strip().lower() == "resolved"
        for row in complaints
    )

    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Total complaints", total)
    metric2.metric("Pending", pending)
    metric3.metric("In progress", in_progress)
    metric4.metric("Resolved", resolved)

    if overdue_complaints:
        st.warning(
            f"{len(overdue_complaints)} complaint(s) have been unresolved for more than 24 hours."
        )
        with st.expander("View overdue complaints"):
            for row in overdue_complaints:
                st.write(
                    f"**{row['complaint_id']}** — {row['location']} — "
                    f"{row['status']} — {row['priority']} priority"
                )
    else:
        st.success("No overdue complaints.")

    st.divider()

    st.subheader("Analytics")
    if complaints:
        chart1, chart2 = st.columns(2)

        category_counts = {}
        priority_counts = {"High": 0, "Medium": 0, "Low": 0}
        for row in complaints:
            category = row["category"]
            category_counts[category] = category_counts.get(category, 0) + 1

            priority = str(row["priority"]).strip().title()
            if priority in priority_counts:
                priority_counts[priority] += 1

        chart1.bar_chart(category_counts)
        chart1.caption("Complaints by category")
        chart2.bar_chart(priority_counts)
        chart2.caption("Complaints by priority")
    else:
        st.info("Analytics will appear after complaints are submitted.")

    st.divider()
    st.subheader("Manage complaints")

    if complaints:
        filter1, filter2 = st.columns(2)
        status_filter = filter1.selectbox(
            "Filter by status",
            ["All", "Pending", "In Progress", "Resolved"],
        )
        category_filter = filter2.selectbox(
            "Filter by category",
            ["All"] + CATEGORIES,
        )

        filtered_rows = []
        for row in complaints:
            status_matches = (
                status_filter == "All"
                or str(row["status"]).strip().lower()
                == status_filter.strip().lower()
            )
            category_matches = (
                category_filter == "All"
                or row["category"] == category_filter
            )
            if status_matches and category_matches:
                filtered_rows.append(row)

        st.dataframe(
            complaint_rows(filtered_rows),
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("Update complaint status")
        complaint_ids = [row["complaint_id"] for row in complaints]
        selected_id = st.selectbox("Select Complaint ID", complaint_ids)
        new_status = st.selectbox(
            "Select new status",
            ["Pending", "In Progress", "Resolved"],
        )

        if st.button("Update Status", use_container_width=True):
            if update_complaint_status(selected_id, new_status):
                st.success("Complaint status updated successfully.")
                st.rerun()
            else:
                st.error("Could not update the complaint.")
    else:
        st.info("No complaints available.")

with track_tab:
    st.subheader("Track your complaint")
    tracking_id = st.text_input(
        "Enter Complaint ID",
        placeholder="Example: CIVIC-12345678",
    )

    if st.button("Track Complaint", type="primary"):
        complaint_id = tracking_id.strip()
        if not complaint_id:
            st.warning("Please enter a Complaint ID.")
        else:
            complaint = get_complaint_by_id(complaint_id)
            if complaint is None:
                st.error("Invalid Complaint ID. Please check and try again.")
            else:
                st.success("Complaint found")
                detail1, detail2 = st.columns(2)
                with detail1:
                    st.write("**Complaint ID:**", complaint["complaint_id"])
                    st.write("**Name:**", complaint["name"])
                    st.write("**Location:**", complaint["location"])
                    st.write("**Category:**", complaint["category"])
                with detail2:
                    st.write("**Status:**", complaint["status"])
                    st.write("**Priority:**", complaint["priority"])
                    st.write("**Created at:**", complaint["created_at"])

                st.write("**Description:**")
                st.info(complaint["description"])

                status = str(complaint["status"]).strip().lower()
                if status == "resolved":
                    st.success("Your complaint has been resolved! ✅")
                elif status == "in progress":
                    st.info("Your complaint is currently being processed. 🔄")
                else:
                    st.warning("Your complaint is pending. ⏳")

with future_tab:
    st.subheader("Future Scope")
    st.write(
        "The following enhancements could make CivicFlow more accessible, "
        "secure, and scalable:"
    )
    st.markdown(
        """
        - **Real AI/LLM classification** for understanding and categorizing complaints
        - **Citizen login** with **OTP verification**
        - **Email/SMS notifications** for complaint updates
        - **Map integration** for locating civic issues
        - **Photo uploads** to provide evidence with complaints
        - **Officer/department login** to manage assigned complaints
        - **Cloud database** for reliable, scalable data storage
        - **Mobile application** for access on smartphones
        - **Multilingual expansion** to support more local languages
        """
    )
