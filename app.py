import streamlit as st
import random

st.set_page_config(page_title="Putting Lab", page_icon="⛳", layout="centered")

EXPECTED = [
    1.14, 1.25, 1.35, 1.44, 1.52, 1.57, 1.62,
    1.66, 1.69, 1.73, 1.76, 1.79, 1.81, 1.83,
    1.85, 1.86, 1.88, 1.89, 1.90, 1.91, 1.93,
    1.94, 1.95, 1.96, 1.96, 1.97, 1.98
]

BREAKS = {
    12: "Downhill",
    1: "Downhill, right to left",
    2: "Downhill, right to left",
    3: "Right to left",
    4: "Uphill, right to left",
    5: "Uphill, right to left",
    6: "Uphill",
    7: "Uphill, left to right",
    8: "Uphill, left to right",
    9: "Left to right",
    10: "Downhill, left to right",
    11: "Downhill, left to right"
}

MISS_TYPES = [
    "Fast left", "Fast", "Fast right",
    "Left", "Right",
    "Slow left", "Slow", "Slow right"
]


def create_round():
    distances = (
        [random.randint(4, 6) for _ in range(5)] +
        [random.randint(7, 10) for _ in range(4)] +
        [random.randint(11, 16) for _ in range(5)] +
        [random.randint(17, 30) for _ in range(4)]
    )
    random.shuffle(distances)

    return [
        {"distance": d, "clock": random.randint(1, 12)}
        for d in distances
    ]


if "holes" not in st.session_state:
    st.session_state.holes = []
    st.session_state.results = []
    st.session_state.current = 0

st.title("⛳ PUTTING LAB")
st.caption("Your personal putting performance tracker")

if not st.session_state.holes:
    st.write("Ready to test your putting?")
    if st.button("START NEW ROUND", type="primary", use_container_width=True):
        st.session_state.holes = create_round()
        st.session_state.results = []
        st.session_state.current = 0
        st.rerun()

else:
    current = st.session_state.current
    holes = st.session_state.holes

    if current < 18:
        hole = holes[current]
        distance = hole["distance"]
        clock = hole["clock"]
        expected = EXPECTED[distance - 4]

        st.progress(current / 18)
        st.caption(f"HOLE {current + 1} OF 18")

        st.divider()

        st.subheader(f"{distance} FEET")
        st.markdown(f"# {clock} O'CLOCK")
        st.write(BREAKS[clock])

        st.metric("TOUR EXPECTED PUTTS", f"{expected:.2f}")

        st.divider()
        st.subheader("How many putts did you take?")

        putts = st.selectbox("Putts taken", [1, 2, 3, 4, 5], key=f"putts_{current}")

        misses = []
        if putts > 1:
            st.subheader("How did you miss?")
            for i in range(putts - 1):
                miss = st.selectbox(
                    f"Miss {i + 1}",
                    MISS_TYPES,
                    key=f"miss_{current}_{i}"
                )
                misses.append(miss)

        if st.button("SUBMIT HOLE", type="primary", use_container_width=True):
            sg = expected - putts

            st.session_state.results.append({
                "hole": current + 1,
                "distance": distance,
                "putts": putts,
                "misses": misses,
                "sg": sg
            })

            st.session_state.current += 1
            st.rerun()

    else:
        st.title("ROUND COMPLETE!")

        results = st.session_state.results
        total_putts = sum(h["putts"] for h in results)
        total_sg = sum(h["sg"] for h in results)

        col1, col2 = st.columns(2)
        col1.metric("Total Putts", total_putts)
        col2.metric("Strokes Gained", f"{total_sg:+.2f}")

        st.subheader("Hole-by-hole results")

        st.dataframe(
            [
                {
                    "Hole": h["hole"],
                    "Distance": f'{h["distance"]} ft',
                    "Putts": h["putts"],
                    "Strokes Gained": round(h["sg"], 2)
                }
                for h in results
            ],
            use_container_width=True,
            hide_index=True
        )

        if st.button("START ANOTHER ROUND", type="primary"):
            st.session_state.holes = []
            st.session_state.results = []
            st.session_state.current = 0
            st.rerun()
