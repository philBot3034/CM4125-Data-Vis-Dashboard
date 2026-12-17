import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.io as pio

#make widescreen
st.set_page_config(
    layout="wide",
    page_title="Flight Data Dashboard"
)

#set text sizes
st.markdown("""
<style>
html, body, [class*="st-"] {
    font-size: 40px;
}

h1 {
    font-size: 80px !important;
}

h2 {
    font-size: 64px !important;
}

h3 {
    font-size: 52px !important;
}
</style>
""", unsafe_allow_html=True)

#set up colour template.
pio.templates["Okabe–Ito"] = pio.templates["plotly"].update(
    layout={
        "colorway": [
            "#E69F00",
            "#56B4E9",
            "#009E73",
            "#F0E442",
            "#0072B2",
            "#D55E00",
            "#CC79A7",
            "#000000"
        ]
    }
)
pio.templates.default = "Okabe–Ito"

#Read data from files 
personal = pd.read_csv("Dashboard/Datasets/PersonalAirportMerge.csv")

domestic = pd.read_csv("Dashboard/Datasets/CleanDomesticDataset.csv")

airports = pd.read_csv("Dashboard/Datasets/AirportInfo.csv")

#Tab 1 - My stats facilitation
#create the airport map
airports[["LAT", "LON"]] = airports["Airport Coordinates"].str.split(",", expand=True).astype(float)
airports_map_plot = px.scatter_map(
    airports, 
    lat="LAT",
    lon="LON",
    hover_name="Airport Name",
    hover_data={
        "IATA Code": True,
        "LAT": False,
        "LON": False
    },
    zoom=2.3,
    height=1400
)
airports_map_plot.update_traces(
    marker=dict(
        size=15
    ),
)

#create the airports by country h-bar graph
airports_country = (airports["Airport Country"].value_counts().reset_index())
airports_country_chart = px.bar(
    airports_country,
    y="Airport Country",
    x="count",
    labels={
        "Airport Country": "Country", 
        "count": "Number of Airports Visited" 
        },
    hover_data={
        "Airport Country": True,
        "count": True,
    },
    orientation="h",
    height=800,
    color_discrete_sequence=["#E69F00"]
)

#create the destination frequency bar graph
destination_frequency = (personal["To Airport"].value_counts().reset_index())
destination_frequency = destination_frequency[destination_frequency["count"]>1]
destination_frequency_chart = px.bar(
    destination_frequency,
    x ="To Airport",
    y ="count",
    labels={
        "count": "Times visited",
        "To Airport": "Airport"
    },
    hover_data={
        "count": True,
        "To Airport": True,
        #"Airport Name": True
    },
    height=800,
    color_discrete_sequence=["#56B4E9"]
)
destination_frequency_chart.update_layout(showlegend=False)

#create the route frequency bar graph
route_frequency = personal.groupby(["From", "To"]).size().reset_index(name="count").sort_values(by="count", ascending=False)
route_frequency["Route"] = (route_frequency["From"] + " to " + route_frequency["To"])
route_frequency = route_frequency[route_frequency["count"]>1]
route_frequency_chart = px.bar(
    route_frequency,
    x ="Route",
    y ="count",
    labels={
        "count": "Times Flown",
        "Route": "Route"
    },
    hover_data={
        "count": True,
        "Route": True,
    },
    height=800,
    color_discrete_sequence=["#E69F00"] 
)

#create international vs domestic pie chart
route_type = pd.DataFrame({
    "UK Domestic": [((personal["Route Type"] == "Domestic") & (personal["From Country"] == "United Kingdom")).sum()],
    "Australia Domestic": [((personal["Route Type"] == "Domestic") & (personal["From Country"] == "Australia")).sum()],
    "Canada Domestic": [((personal["Route Type"] == "Domestic") & (personal["From Country"] == "Canada")).sum()],
    "Japan Domestic": [((personal["Route Type"] == "Domestic") & (personal["From Country"] == "Japan")).sum()],
    "International": [(personal["Route Type"] == "International").sum()],
})
route_type_chart = px.pie(
    route_type,
    values=route_type.iloc[0],
    names=route_type.columns,
    height=1500
)
route_type_chart.update_traces(
    marker=dict(line=dict(color="#000000", width=7)),
    textposition="auto", textinfo="percent+label",
    textfont=dict(size=50),
    hovertemplate="<b>Flight Type: %{label}</b><br>Number of Flights: %{value}<extra></extra>"
)

#create the aircraft frequency h-bar graph
planes = (personal["Aircraft Type Name"].value_counts().reset_index())
planes_frequency_chart = px.bar(
    planes,
    x="count",
    y="Aircraft Type Name",
    orientation="h",
    labels={
        "Aircraft Type Name": "Aircraft Type",
        "count": "Number of times flown"
    },
    height=800,
    color_discrete_sequence=["#56B4E9"]
)

#create the manufacturer pie chart
manufacturer_count = (personal["Aircraft Manufacturer"].value_counts().reset_index())
manufacturer_count_chart = px.pie(
    manufacturer_count,
    values="count",
    names="Aircraft Manufacturer",
    labels={
        "count": "Number of aircraft flown",
    },
    height=1300
)
manufacturer_count_chart.update_traces(
    marker=dict(line=dict(color="#000000", width=7)),
    textposition="auto", textinfo="percent+label",
    textfont=dict(size=50)
)

#create the early vs on time vs late pie chart
arrival_delay = pd.DataFrame({
    "Early": [(personal["Gate Arrival Delay"] < 0).sum()],
    "Late": [(personal["Gate Arrival Delay"] > 0).sum()],
    "On Time": [(personal["Gate Arrival Delay"] == 0).sum()],
})
arrival_delay_chart = px.pie(
    arrival_delay,
    values=arrival_delay.iloc[0],
    names=arrival_delay.columns,
    height=1300
)
arrival_delay_chart.update_traces(
    marker=dict(line=dict(color="#000000", width=7)),
    textposition="auto", textinfo="percent+label",
    textfont=dict(size=50),
    hovertemplate="<b>Flight Performance: %{label}</b><br>Number of Flights: %{value}<extra></extra>"
)

#Tab 2 facilitation
arrival_delay_columns = [
    "arrival_flights_early_percent",
    "arrival_flights_0_to_15_minutes_late_percent",
    "arrival_flights_between_16_and_30_minutes_late_percent",
    "arrival_flights_between_31_and_60_minutes_late_percent",
    "arrival_flights_between_61_and_360_minutes_late_percent",
    "arrival_flights_more_than_360_minutes_late_percent",
    "arrival_flights_cancelled_percent"
]
long_dom_data = domestic.melt(
    id_vars=["Flight ID"],
    value_vars=arrival_delay_columns,
    var_name="Delay Time Range",
    value_name="Percentage"
)



#Page Title
st.title(f"Flight Data Dashboard")
st.subheader(f"Stuart Philpot - 2309914")

#Tabs
tab_1, tab_2 = st.tabs([
    "My Stats",
    "Me Vs. The British Public"
])

#My stats tab
with tab_1:
    #Airports setion header
    st.markdown(f"# Airports ")
    st.markdown(f"In total I have visited 25 airports across 10 Countries.")

    #map of all airports. 
    st.markdown(f"### You can see them all ploted on this map - feel free to explore: ")
    st.plotly_chart(airports_map_plot)

    #airports by country
    left_column, right_column = st.columns([1, 2])
    with left_column:
        st.markdown(f"### Number of airports in each country:")
        st.markdown("This chart shows how many airports I have been to in each country.")
    with right_column:
        st.plotly_chart(airports_country_chart)

    #top destinations. 
    left_column, right_column = st.columns([1, 2])
    with left_column:
        st.markdown(f"### These are my top Destinations:")
        st.markdown(f"This chart shows the number of times I have flown into an airport.  \n It only shows the airports I have flown into more than once.")
        st.markdown(f"The airport I fly to most often is Heathrow Airport with 13 flights landing there.")
    with right_column:
        st.plotly_chart(destination_frequency_chart)

    #Routes section header
    st.markdown(f"# Routes ")
    st.markdown(f"In total I have flown 42 uniuqe routes between diferent airports.")
    #top routes
    left_column, right_column = st.columns([1, 2])
    with left_column:
        st.markdown(f"### These are my top Routes:")
        st.markdown(f"This chart shows the number of times I have flown form one airport to another.  \n It only shows routes I have flown more than once.")
        st.markdown(f"The Route I have Flown the most is the Aberdeen to Heathrow Route with 5 flights.")
    with right_column:
        st.plotly_chart(route_frequency_chart)

    #route type
    left_column, right_column = st.columns([1, 2])
    with left_column:
        st.markdown(f"### Crossing Borders")
        st.markdown(f"This chart shows the number of UK Domestic flights, Overseas Domestic Flights and International Flights I have taken.")
        st.markdown(f"""
        | Flight Type | No. of Flights |
        |:----------|----------:|
        | International | 26 |
        | UK Domestic | 17 |
        | Australia Domestic | 5 |
        | Canada Domestic | 1 |
        | Japan Domestic | 1 |""")
    with right_column:
        st.plotly_chart(route_type_chart)

    #Aircraft section header
    st.markdown(f"# Aircraft ")
    st.markdown(f"I have flown on 16 diferent aircraft types made by 5 manufacturers.")

    #Most flown aircraft
    left_column, right_column = st.columns([1, 2])
    with left_column:
        st.markdown(f"### My top Aircraft: ")
        st.markdown(f"This chart shows the number of times I have flown on each type of aircraft. ")
        st.markdown(f"The Airbus A320 and the Boeing 787-9 are two of my most frequently flown aircraft. Both have been flown 7 times.")
    with right_column:
        st.plotly_chart(planes_frequency_chart)

    #example images of Aircraft
    left_column, right_column = st.columns([1, 1])
    with left_column:
        st.markdown(f"This is an Airbus A320:")
        st.image("Dashboard/Images/A320.jpeg", caption="Airbus A320. Photo taken at Aberdeen airport by Stuart Philpot.", use_container_width=True)
    with right_column:
        st.markdown(f"This is a Boeing 787:")
        st.image("Dashboard/Images/CAN05153.jpg", caption="Boeing 787. Photo taken at Heathrow airport by Stuart Philpot.", use_container_width=True)

    #manufactuer pi chart
    left_column, right_column = st.columns([1, 2])
    with left_column:
        st.markdown(f"### Aircraft Manufacturers")
        st.markdown(f"The manufacturers that built the aircraft I have flown on are:") 
        st.markdown(f"""
        | Manufacturuer | No. Aircraft Flown |
        |:----------|----------:|
        | Airbus | 22 |
        | Boeing | 18 |
        | Embraer | 7 |
        | ATR | 2 |
        | De Havilland Canada | 1 |""")
    with right_column:
        st.plotly_chart(manufacturer_count_chart)

    #shortest and longest section header
    st.markdown(f"# Flight Punctuality")

    #on time pie chart
    left_column, right_column = st.columns([1, 2])
    with left_column:
        st.markdown(f"### Overall Punctuality")
        st.markdown(f"Across my 50 flights half of them have arrived late.   \n But how late are we talking?") 
        st.markdown(f"When a flight is late on avarage it will be 44 Minutes 32 Seconds late.")
        st.markdown(f"And when a flight is early on avarage it will be 11 Minutes 36 Seconds early")
    with right_column:
        st.plotly_chart(arrival_delay_chart)

    #Latest flight 
    left_column, right_column = st.columns([1, 2])
    with left_column:
        st.markdown("### The latest I have ever been.")
        st.markdown(f"My latest arival was a flight from Heathrow to Edinburgh.  \n It was scheduled to arrive at 14:45.  \n It actualy arrived at 19:40.  \n Thats a delay of 4 Hours and 55 Minutes")
        st.markdown(
f"""So what went wrong?  \n
Well the date of that flight was actualy the 8th of september 2026, 
the day that air trafic control in the UK 'Crashed' [bad choice of words]  \n
We all boarded as usual and almost as soon as the doors were shut and the jet bridge was pulled back the Captain announced that no takeoffs were permitted from Heathrow due to a failure of ATC.  \n
We then spent 5 Hours and 18 Minutes waiting for permision to take off. I think I was the only passenger who was at all positive about this - I'd get to spend longer on the plane. 
We were one of only 30 flights to take off at Heathrow that afternoon.  \n So I was pretty lucky to have made it to Edinburgh at all.
""")
    with right_column:
        st.image("Dashboard/Images/BBCNews.jpg", use_container_width=True)
        st.page_link(page="https://www.bbc.co.uk/news/articles/ce8x3dp1zpxo", label="BBC News report on air trafic control failure")

#Me Vs. The British Public
with tab_2:
    st.title(f"UK Domestic Flight Statistics")

    #dictionary for flights dropdown
    dom_flight_dict = {
              "ABERDEEN to GATWICK Oct 22": 1,
              "HEATHROW to ABERDEEN Oct 22": 2,
              "ABERDEEN to MANCHESTER Dec 22": 3,
              "MANCHESTER to ABERDEEN Dec 22": 4,
              "GATWICK to ABERDEEN Jan 24": 5, 
              "ABERDEEN to HEATHROW Jun 24": 6,
              "HEATHROW to ABERDEEN Jun 24": 7,
              "ABERDEEN to HEATHROW Dec 24": 8,
              "EDINBURGH to LONDON CITY May 25": 9,
              "ABERDEEN to HEATHROW Aug 25": 10,
              "LONDON CITY to EDINBURGH Sep 25": 11,
              "EDINBURGH to HEATHROW Dec 25": 12,
              "HEATHROW to EDINBURGH Jan 26": 13,
              "ABERDEEN to HEATHROW Feb 26": 14,
              "HEATHROW to ABERDEEN Mar 26": 15,
              "ABERDEEN to HEATHROW Jul 26": 16,
              "HEATHROW to EDINBURGH Sep 26": 17  
            }

    #select box
    dom_flight_select = st.selectbox(
        "Choose a flight to see how my experiance compares to the public",
        list(dom_flight_dict.keys())
    )

    dom_flight_id = dom_flight_dict[dom_flight_select]

    dom_flight = long_dom_data[
        long_dom_data["Flight ID"] == dom_flight_id
    ]

    #chart showing the avarage delay times for the selected flight
    delay_stats_chart = px.bar(
        dom_flight,
        x="Delay Time Range",
        y="Percentage",
        color="Delay Time Range",
        labels={
            "arrival_flights_early_percent": "Early"
        },
        height=1200
    )
    delay_stats_chart.update_xaxes(
        tickvals=[
            "arrival_flights_early_percent",
            "arrival_flights_0_to_15_minutes_late_percent",
            "arrival_flights_between_16_and_30_minutes_late_percent",
            "arrival_flights_between_31_and_60_minutes_late_percent",
            "arrival_flights_between_61_and_360_minutes_late_percent",
            "arrival_flights_more_than_360_minutes_late_percent",
            "arrival_flights_cancelled_percent"

        ],
        ticktext=[
            "Early",
            "0 to 15 mins Late",
            "16 to 30 mins Late",
            "31 to 60 mins Late",
            "61 to 360 mins Late",
            "over 360 mins Late",
            "Cancelled"

        ]
    )

    avg_delay_vs = pd.DataFrame()

    avg_delay_vs["My Delay"] = personal.loc[
        (personal["Route Type"] == "Domestic") &
        (personal["From Country"] == "United Kingdom"),
        "Gate Arrival Delay"
    ].reset_index(drop=True)

    avg_delay_vs["Average Delay"] = domestic[
        "arrival_average_delay_mins"
    ].reset_index(drop=True)

    avg_delay_vs.index = range(1, len(avg_delay_vs) + 1)
    avg_delay_vs = avg_delay_vs.reset_index(names="Flight ID")

    #convert decimal time to mins and seconds
    def mins_secs_convert(time):
        t_seconds = round(time*60)
        minutes, seconds = divmod(t_seconds, 60)
        return f"{minutes} Minutes {seconds} Seconds."
    delay_min_sec = mins_secs_convert(avg_delay_vs.loc[avg_delay_vs["Flight ID"] == dom_flight_id,"My Delay"].iloc[0])
    
    #show chart and my delay for selected flight

    st.plotly_chart(delay_stats_chart)

    avg_delay = avg_delay_vs[
        avg_delay_vs["Flight ID"] == dom_flight_id
    ]
    #average delay vs my delay comparison
    def delay_comparison_text():
            if (avg_delay_vs.loc[avg_delay_vs["Flight ID"] == dom_flight_id,"My Delay"].iloc[0]) > float(avg_delay['Average Delay'].iloc[0]):
                return st.markdown(f"### I was later than the average passenger on that route that month.")
            
            else:
                return st.markdown(F"### I was earlier than the average passenger that on that route that month."), 

    def delay_comparison_image():
        if (avg_delay_vs.loc[avg_delay_vs["Flight ID"] == dom_flight_id,"My Delay"].iloc[0]) > float(avg_delay['Average Delay'].iloc[0]):
            return st.image("Dashboard/Images/disappointed-face_1f61e.png", use_container_width=True)
        else:
            return st.image("Dashboard/Images/partying-face_1f973.png", use_container_width=True)
    st.markdown(f"## How did my flight compare with the average?")
    left_column, centre_column, right_column = st.columns([2, 1, 0.5])
    with left_column:
        st.markdown(f"The average delay was {avg_delay['Average Delay'].iloc[0]:.1f} minutes  \n My delay was: {delay_min_sec}")
        delay_comparison_text()
    with centre_column:
        delay_comparison_image()
