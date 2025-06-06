import altair as alt
import pandas as pd

# Data from the chart
data = pd.DataFrame({
    'Country': ['Australia', 'China', 'Hong Kong', 'India', 'Indonesia', 'Japan',
                'Malaysia', 'New Zealand', 'Singapore', 'South Korea',
                'Sri Lanka', 'Taiwan', 'Thailand', 'Vietnam'],
    'Speed (Mbps)': [7.8, 3.6, 15.8, 2.0, 3.1, 15.0, 4.3, 8.6, 12.2, 20.5, 4.1, 10.0, 8.2, 3.4]
})

# Create bar chart
chart = alt.Chart(data).mark_bar().encode(
    x=alt.X('Country:N', title='Country', axis=alt.Axis(labelAngle=0, labelFontSize=12, titleFontSize=12)),
    y=alt.Y('Speed (Mbps):Q', title='Speed (Mbps)', axis=alt.Axis(grid=True, labelFontSize=12, titleFontSize=12))
).properties(
    title=alt.TitleParams(
        text='Average Internet Speeds in Asia',
        fontSize=24,
        anchor='start'
    ),
    width=900,
    height=400
)

data.to_csv("item6_table.csv")
chart.save("item6.png")