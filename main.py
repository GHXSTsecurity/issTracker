import requests
from haversine import haversine, Unit
import math

def get_user_location():
    try:
        r = requests.get("https://ipinfo.io/json", timeout=5)
        r.raise_for_status()
        loc = r.json()["loc"].split(",")
        user_lat = float(loc[0])
        user_lon = float(loc[1])
        user_loc = (user_lat, user_lon)
        return user_loc
    except:
        print("IP lookup failed falling back to manual")
        user_lat = input("input your current latitude: ")
        user_lon = input("input your current longitude: ")
        user_loc = (float(user_lat), float(user_lon))
    return user_loc
def get_iss_location():
    try:
        ISSapi = 'http://api.open-notify.org/iss-now.json'
        r = requests.get(ISSapi)
        data = r.json()
        iss_lon = data["iss_position"]["longitude"]
        iss_lat = data["iss_position"]["latitude"]
        iss_loc = (float(iss_lat), float(iss_lon))
    except requests.RequestException as e:
        print(e)
        raise
    return iss_loc
def ISS_Distance_Calc(user_loc, iss_loc):
    try:
        iss_distance = haversine(iss_loc, user_loc, unit='mi')
        iss_distance_rounded = round(iss_distance, 2)
    except (ValueError, TypeError, KeyError) as e:
        raise RuntimeError("Distance calc failed") from e
    return iss_distance_rounded

def radar_math(user_loc, iss_loc):
    user_lon, user_lat = map(math.radians, user)                                                    #Convert to radians from degrees
    iss_lon, iss_lat = map(math.radians, iss)                                                       #Convert to radians
    dlon = iss_lon - user_lon                                                                       #difference in longitude = angular seperation east/west

    east = math.cos(iss_lat) * math.sin(dlon)
                                                                                                    #sin(dlon) corrects for longitude shrinking as you move towards the poles, cos(ISS_lat) gives us our east v west direction
                                                                                                    #east component of the ISS direction vector

    north = (math.cos(user_lat) * math.sin(iss_lat)                                                    #How north is the object relative to my latitude
             - math.sin(user_lat) * math.cos(iss_lat) * math.cos(dlon))                                  #correction for radial coordinates aka the earths curved our graph will be 2D
                                                                                                    #North Component of the ISS direction vector result is a signed north/south projection onto our local tangent plane

    azimuth_radians = math.atan2(east, north)
                                                                                                    #Computes the direction in radians expressed in pi, takes in east and north and gives out angle measured clockwise from north while preserving quadrant
    if azimuth_radians < 0:
        azimuth_radians += 2 * math.pi
    azimuth_mils = azimuth_radians * (6400 / (2 * math.pi))
                                                                                                    #Converts radians to mils
    return azimuth_mils

if __name__ == "__main__":
    iss = get_iss_location()
    user = get_user_location()
    print(radar_math(user, iss))
    print(ISS_Distance_Calc(user,iss))
