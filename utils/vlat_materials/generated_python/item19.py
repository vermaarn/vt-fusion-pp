import altair as alt
import pandas as pd

# Data
data = pd.DataFrame({
    'Brand': ['Apple', 'Samsung', 'Huawei', 'Lenovo', 'Xiaomi', 'Others'],
    'Market Share': [15, 25, 13, 7, 13, 27],
})

colors = ['#d9534f', '#5b9bd5', '#70ad47', '#a569bd', '#f79646', '#bfbfbf']
# Pie chart
chart = alt.Chart(data).mark_arc(innerRadius=0).encode(
    theta=alt.Theta(field="Market Share", type="quantitative"),
    color=alt.Color(field="Brand", type="nominal",
                    scale=alt.Scale(domain=data['Brand'], range=colors),
                    legend=None),
    tooltip=["Brand", "Market Share"]
).properties(
    width=400,
    height=400,
    title=alt.TitleParams(
        text="Global Smartphone Market Share (%)",
        fontSize=24,
        fontWeight="bold",
        anchor="start"
    )
)

# Add labels
labels = alt.Chart(data).mark_text(radius=160, fontSize=12).encode(
    theta=alt.Theta(field="Market Share", type="quantitative"),
    text=alt.Text(field="Brand"),
    color=alt.value("black")
)

chart = chart + labels
chart.save("item19.png")
data.to_csv("item19_table.csv")
