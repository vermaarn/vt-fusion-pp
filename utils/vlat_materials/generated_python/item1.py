import altair as alt
import pandas as pd

# Data
data = pd.DataFrame({
    'Month': ['January', 'February', 'March', 'April', 'May', 'June',
              'July', 'August', 'September', 'October', 'November', 'December'],
    'Oil Price': [48.0, 50.2, 47.8, 59.6, 61.3, 59.0, 46.4, 45.1, 44.5, 42.6, 40.7, 36.6]
})

# Chart
chart = alt.Chart(data).mark_line(point=True).encode(
    x=alt.X('Month', sort=list(data['Month']),
            axis=alt.Axis(
                title='Month',
                titleFontSize=14,
                labelFontSize=14,
                labelAngle=0,  # Horizontal labels
                titlePadding=10  # spacing between title and axis
            )),
    y=alt.Y('Oil Price', scale=alt.Scale(domain=[35, 65]),
            axis=alt.Axis(
                title='Oil Price ($ per barrel)',
                titleFontSize=14,
                labelFontSize=14,
                values=[35, 40, 45, 50, 55, 60, 65],
                titlePadding=10
            ))
).properties(
    title=alt.TitleParams(
        text='Monthly Oil Price History in 2015',
        fontSize=28,
        anchor='start',
        fontWeight='bold'
    ),
    width=1000,
    height=500
).configure_axis(
    grid=True
).configure_point(
    size=50
)

data.to_csv("item1_table.csv")
chart.save("item1.png")
chart.save("item1.json")