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


# ## Scatterplot
# Q: In city Z, what is the approximate average number of new buildings built from 1950 to 1952? \
# A. 20 \
# B. 30 \
# C. 40 * \
# D. 50
#

set.seed(3)
x_years <- seq(from=1950, to=1952)
df_point <- data.frame(x=x_years, y=c(30, 50, 40))
x_years_labels <- seq(0, 60, 10)

point_avg <- ggplot(data=df_point, aes(x=x, y=y)) +
  geom_point(size=6, color = "sienna4") +
  geom_hline(yintercept = c(30), linetype="dashed", size=1) +
  coord_cartesian(xlim=c(1950, 1952), ylim=c(0, 60), expand=TRUE, clip="off") +
  ylab("Number of New Buildings") +
  ggtitle("Number of New Buildings in City Z") +
  scale_y_continuous(labels=x_years_labels, breaks=x_years_labels) +
  scale_x_continuous(labels=x_years, breaks = x_years) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        ) +
  annotate("text", x= 1952.1, y=28, label="Average")
point_avg