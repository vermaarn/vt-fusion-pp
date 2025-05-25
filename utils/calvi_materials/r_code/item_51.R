# imports
library(tidyverse)
library(ggplot2)
library(usmap)
library(ggh4x)
library(cowplot)
library(colorspace)
library(colorblindr)
library(plotly)

# Parameters of Visualizations
map_asp_ratio <- 11/16
bar_asp_ratio <- 16/16
line_asp_ratio <- 10/16
scatter_asp_ratio <- 9/16
x_label_size <- 12
y_label_size <- 12
month_labels <- c("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
week_labels <- c("Mon","Tue","Wed","Thu","Fri","Sat","Sun")


#
#
# ## Line chart
# Q: True or False: Monthly sales for store B is increasing from Jan to Dec. \
# A. True \
# B. False * \
# C. Cannot be inferred / Inadequate Information
#

set.seed(123)
x_values <- seq(as.Date("2000-01-01"), as.Date("2000-12-01"), by="months")
df_A <- data.frame(x=x_values, y=sort(sample(seq(from=1000, to=3000, by=5), size=12,replace=FALSE)), Store=rep(c("A"), 12))
df_B <- data.frame(x=x_values, y=sort(sample(seq(from=1000, to=3000, by=5), size=12,replace=FALSE), decreasing=TRUE), Store=rep(c("B"), 12))

df_lines <- rbind(df_A, df_B)

lines_chart_highlight <- ggplot(df_lines, aes(x=x, y=y, color=Store)) +
  geom_line(aes(linetype=Store), position = "identity", size=1.5) +
  ylab("Sales ($)") +
  ggtitle("Monthly Sales for Stores A and B") +
  scale_x_continuous(labels = month_labels, breaks = x_values) +
  coord_cartesian(expand=TRUE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
    ) +
  scale_color_manual(name="Store", values=c("midnightblue", "gray70"))
lines_chart_highlight