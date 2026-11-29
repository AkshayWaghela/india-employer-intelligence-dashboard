
                st.dataframe(
                    comparison,
                    use_container_width=True,
                    hide_index=True
                )

    # DATA QUALITY

    st.divider()

    st.subheader("Data quality overview")

    if completeness_col:

        comp = numeric_series(
            filtered,
            completeness_col
        ).dropna()

        if not comp.empty:

            fig = px.histogram(
                comp,
                nbins=20,
                title="Distribution of data completeness",
                template=PLOTLY_TEMPLATE
            )

            fig.update_layout(
                height=350,
                xaxis_title="Data completeness",
                yaxis_title="Company records"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.metric(
                "Average data completeness",
                f"{comp.mean():.1f}%"
            )

    else:

        st.info(
            "No data completeness percentage field was found."
        )

    # MISSING FIELDS

    if "Missing_Field_Count" in filtered.columns:

        miss = numeric_series(
            filtered,
            "Missing_Field_Count"
        ).dropna()

        if not miss.empty:

            fig = px.histogram(
                miss,
                nbins=15,
                title="Distribution of missing field counts",
                template=PLOTLY_TEMPLATE
            )

            fig.update_layout(
                height=330,
                xaxis_title="Missing fields per record",
                yaxis_title="Company records"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )


# ============================================================
# 8. FOOTER & DATA CAVEAT
# ============================================================

st.divider()

st.markdown(
    """
    <p class="small-note">
    Analytical note: Company ratings and review volumes describe
    the supplied dataset. They do not establish causation or
    represent a verified employee-wide survey. Check the original
    source, collection date and field definitions before drawing
    conclusions.
    </p>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 9. DOWNLOAD FILTERED DATA
# ============================================================

csv = filtered.to_csv(
    index=False
).encode("utf-8-sig")

st.sidebar.divider()

st.sidebar.download_button(
    "⬇ Download filtered data",
    data=csv,
    file_name="employer_intelligence_filtered.csv",
    mime="text/csv",
    use_container_width=True
)

st.sidebar.caption(
    "India Employer Intelligence Dashboard"
)
