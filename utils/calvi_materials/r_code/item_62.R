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
# # Scatterplot
# ## Problem 1
# Q: Is there a positive relationship between SAT score and annual family income for students in city Z? \
# A. Yes * \
# B. No \
# C. Cannot be inferred / Inadequate Information
#

set.seed(123)
x_values <- seq(from=20000, to=100000, by=500)
x_labels <- c(20000,40000,60000,80000,"100000")
transform <- function (x) {
  return (0.00875*x + 625)
}
y_values <- unlist(lapply(x_values, transform))
y_values <- y_values + rnorm(161, mean = 5, sd=50)

df_scatter <- data.frame(x=x_values, y=y_values)

scatter_plot <- ggplot(df_scatter, aes(x=x, y=y)) +
  geom_point() +
  ylim(600,1600)+
  theme_classic() +
  scale_x_continuous(labels=x_labels) +
  xlab("Student's Annual Family Income ($)") +
  ylab("SAT Score") +
  ggtitle("SAT Score vs. Annual Family Income for Students in City Z") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio)

scatter_plot