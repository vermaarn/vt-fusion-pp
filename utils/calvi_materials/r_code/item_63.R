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
# ## Problem 2
# Q: Which of the following is true about the residents in towns X and Y? \
# A: Most residents in town X spend more than 6 hours outdoors every week. \
# B: There is a negative relationship between sleep quality score and average weekly hours spent outdoors for town X. \
# C: There is a positive relationship between sleep quality score and average weekly hours spent outdoors for town Y. * \
# D: None of the above.
#

set.seed(123)
trend_x <- as.double(seq(from=1, to=12, by=0.04))
x_values_A <- as.double(seq(from=1, to=6.5, by=0.04))
x_values_B <- as.double(seq(from=5, to=11.5, by=0.04))

transform_A <- function (x) {
  if (x < 2) {
         return (runif(1, min = 80, max = 900))
  } else if (x < 4) {
       return (runif(1, min = 200, max = 1000))
  }
      return (runif(1, min = 350, max = 1100))
}

transform_B <- function (x) {
  if (x < 8) {
    return (runif(1, min = 400, max = 1200))
  } else if (x < 10) {
   return (runif(1, min = 700, max = 1500))
  }
  return (runif(1, min = 900, max = 1700))
}

y_values_A <- unlist(lapply(x_values_A, transform_A))
y_values_B <- unlist(lapply(x_values_B, transform_B))
y_values_trend <- unlist(lapply(trend_x, transform_trend))
df_scatter_A <- data.frame(x=x_values_A, y=y_values_A, Town=rep(c("X"), 6))
df_scatter_B <- data.frame(x=x_values_B, y=y_values_B, Town=rep(c("Y"), 163))
df_scatter_simpsons_group <- rbind(df_scatter_A, df_scatter_B)
df_scatter_simpsons_group <- df_scatter_simpsons_group %>%
  mutate(y = y/150)
df_trend <- data.frame(x=trend_x, y=y_values_trend)
df_trend <- df_trend %>%
  mutate(y = y /150)

simpsons_group_scatter_plot <- ggplot() +
  geom_point(data=df_scatter_simpsons_group, aes(x=x, y=y, color=Town)) +
  theme_classic() +
  xlab("Average Weekly Hours Spent Outdoors") +
  ylab("Sleep Quality Score") +
  ggtitle("Hours Spent Outdoors vs. Sleep Quality Score for Residents in Towns X and Y") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  scale_color_manual(name="Towns", values=c("#253494", "#a1dab4"))

simpsons_group_scatter_plot