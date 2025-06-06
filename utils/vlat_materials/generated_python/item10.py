import altair as alt
import pandas as pd

# Data
data = pd.DataFrame({
    'City': ['New York City', 'Las Vegas', 'Honolulu', 'Atlanta', 'Boston',
             'Washington D.C.', 'Chicago', 'Orlando', 'San Francisco', 'Seattle'],
    'Sandwich': [25, 17, 18, 21, 21, 19, 21, 17, 17, 14],
    'Water': [4, 7, 6, 5, 5, 4, 3, 5, 6, 4],
    'Peanuts': [8, 11, 12, 9, 10, 9, 9, 10, 8, 7],
    'Soda': [5, 6, 4, 5, 5, 6, 6, 4, 5, 4],
    'Vodka': [14, 13, 11, 11, 9, 10, 9, 9, 9, 8]
})

# Long format
data_long = data.melt(id_vars='City', var_name='Item', value_name='Cost')
data_long.to_csv("item10_table.csv")

# Define stacking order
item_order = ['Sandwich', 'Water', 'Peanuts', 'Soda', 'Vodka']
order_mapping = {item: i for i, item in enumerate(item_order)}
data_long['ItemOrder'] = data_long['Item'].map(order_mapping)

data = data_long

# Define the color mapping consistent with the image
color_scale = alt.Scale(domain=item_order,
                        range=['#5e8cc3', '#74ae53', '#c23b3b', '#825897', '#db7b24'])

# Create the chart
chart = alt.Chart(data).mark_bar().encode(
    x=alt.X('City:N', title='City', sort="-y", 
            axis=alt.Axis(labelAngle=0, 
                          labelFontSize=12, 
                          titleFontSize=14,
                          titleAnchor="end",
                          titleAlign="center",)),
    y=alt.Y('sum(Cost):Q', title='Cost ($)', 
            axis=alt.Axis(
                grid=True, 
                labelFontSize=12, 
                titleFontSize=14,
                titleAnchor="end",
                titleAlign="right",
                titlePadding=-70,
                titleAngle=0,
                )),
    color=alt.Color('Item:N', scale=color_scale, legend=alt.Legend(title=None, labelFontSize=12)),
    order=alt.Order('ItemOrder:O')
).properties(
    width=900,
    height=400,
    title=alt.TitleParams(
        text='Hotel Costs of Room Service',
        fontSize=28,
        fontWeight='bold',
        anchor='start'
    )
)

chart
chart.save("item10.png")
chart.save("item10.json")
