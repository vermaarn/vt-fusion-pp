import altair as alt
import pandas as pd

def create_test_accuracy_chart(
        ci_df: pd.DataFrame, 
        domain_order: list, 
        item_level_data: pd.DataFrame | None, 
        test_domain_colors=[],
        category_order=[],
        color_order=[],
    ):
    """ 
    Generate chart for point estimate and confidence intervals overlayed with item level scatteplots
    ci_df: contains information for point and confidence intervals with 3 columns: 'value', 'ci_lower', 'ci_upper', 
    and 'category' (i.e category for the given CIs)
    """
    if not category_order:
        category_order = ci_df['category'].unique()

    if not color_order:
        color = alt.Color()
    else:
        color_scale = alt.Scale(domain=domain_order, range=test_domain_colors)
        color = alt.Color('category:N', scale=color_scale, legend=None)

    # Create dot+error bar plot
    chart = alt.Chart(ci_df).mark_point(filled=True, size=75, opacity=1).encode(
        x=alt.X('category:N', title='Category', scale=alt.Scale(domain=domain_order)),
        y=alt.Y('value:Q', title='Prop. Correct'),
        color=color,
    ) + alt.Chart(ci_df).mark_rule(strokeWidth=2).encode(
        x=alt.X('category:N'),
        y=alt.Y('ci_lower:Q'),
        y2='ci_upper:Q',
        color=alt.Color('category:N', legend=None),
        opacity=alt.value(1)
    )
    
    scatter_plot = alt.Chart(item_level_data).mark_point(filled=True).encode(
        x=alt.X('category:N', title='Category'),
        y=alt.Y("is_correct:Q",),
        xOffset="jitter:Q",
        color=alt.Color('category:N', legend=None),
        size=alt.value(16),
        opacity=alt.value(0.3)
    )

    return (chart + scatter_plot)