import json
import logging
import requests
import pandas as pd
from bs4 import BeautifulSoup
 

logging.basicConfig(
    filename="allponeus.log",
    level=logging.DEBUG,
    filemode="w",
    format="%(asctime)s:%(lineno)d:%(levelname)s:%(name)s:%(message)s",
)


def flatten_json():

    def flatten(json_data):
        updated_json_list = []

        if type(json_data) == list:
            for json_object in json_data:
                to_be_flat_dict = {}

                for d_k, d_v in json_object.items():
                    if type(d_v) == dict:
                        to_be_flat_dict.update(dict_flatten_json(d_k, d_v))

                    elif type(d_v) == list:
                        to_be_flat_dict.update(list_flatten_json(d_k, d_v))

                    else:
                        to_be_flat_dict[d_k] = d_v

                updated_json_list.append(to_be_flat_dict)

        elif type(json_data) == dict:
            to_be_flat_dict = {}
            for d_k, d_v in json_data.items():
                if type(d_v) == dict:
                    data = dict_flatten_json(d_k, d_v)
                    to_be_flat_dict.update(data)

                elif type(d_v) == list:
                    to_be_flat_dict.update(list_flatten_json(d_k, d_v))

                else:
                    to_be_flat_dict[d_k] = d_v

            updated_json_list.append(to_be_flat_dict)

        else:
            pass

        return updated_json_list


    def dict_flatten_json(dict_key, dict_value, c_str=None):
        dictionary_fun_dict = {}

        for d_k, d_v in dict_value.items():
            if type(d_v) == dict:
                if c_str:
                    dictionary_fun_dict.update(
                        dict_flatten_json(d_k, d_v, c_str=str(c_str) + str(dict_key))
                    )
                else:
                    dictionary_fun_dict.update(
                        dict_flatten_json(d_k, d_v, c_str=str(dict_key))
                    )

            if type(d_v) == list:
                if c_str:
                    dictionary_fun_dict.update(
                        list_flatten_json(d_k, d_v, c_str=str(c_str) + str(dict_key))
                    )
                else:
                    dictionary_fun_dict.update(
                        list_flatten_json(d_k, d_v, c_str=str(dict_key))
                    )

            else:
                if c_str:
                    dictionary_fun_dict[
                        str(c_str) + "_" + str(dict_key) + "_" + str(d_k)
                    ] = d_v

                else:
                    dictionary_fun_dict[str(dict_key) + "_" + str(d_k)] = d_v

        return dictionary_fun_dict


    def list_flatten_json(d_k, d_v, c_str=None):
        list_fun_dict = {}

        for lst_index, lst_obj in enumerate(d_v):
            if type(lst_obj) == dict:
                if c_str:
                    list_fun_dict.update(
                        dict_flatten_json(lst_index, lst_obj, c_str=c_str + d_k)
                    )
                else:
                    list_fun_dict.update(
                        dict_flatten_json(lst_index, lst_obj, c_str=str(d_k))
                    )

            elif type(lst_obj) == list:
                if c_str:
                    list_fun_dict.update(
                        list_flatten_json(d_k, d_v, c_str=str(c_str) + str(d_k))
                    )
                else:
                    list_fun_dict.update(list_flatten_json(d_k, d_v, c_str=str(d_k)))

            else:
                if c_str:
                    list_fun_dict[
                        str(c_str) + "_" + str(d_k) + "_" + str(lst_index)
                    ] = lst_obj
                else:
                    list_fun_dict[str(d_k) + "_" + str(lst_index)] = lst_obj

        return list_fun_dict


    def convert_json_to_csv(json_data, csv_filename):
        try:
            flattened_data = flatten(json_data)

        except Exception as e:
            print("Error occurred while flattening JSON:", str(e))

        try:
            df = pd.DataFrame(flattened_data)
            df.to_csv(csv_filename, index=False, encoding="utf-8")
        except:
            print("Error occurred while writing CSV file.")


    read_json = json.load(open('allponeus_data.json'))
    flatten(read_json)
    convert_json_to_csv(read_json,'allponeus_data.csv')


def pagination(main_url):

    page_number = 1
    products_urls_list = [] 

    while True:
        payload_10 = { 'api_key': '1d29ea70daa804f1eae77f4a84e29b3f', 'url': f"{main_url}page={page_number}", 'premium': 'true' }
        payload_25 = { 'api_key': '1d29ea70daa804f1eae77f4a84e29b3f', 'url': f"{main_url}page={page_number}", 'render': 'true', 'premium': 'true' }

        while True:
            try:
                response = requests.get('https://api.scraperapi.com/', params=payload_10)
                if response.status_code == 200:
                    break
                logging.debug(f"Request Error : {response.status_code}--{main_url}page={page_number}")
                try:
                    response = requests.get('https://api.scraperapi.com/', params=payload_10)
                    if response.status_code == 200:
                        break
                    logging.debug(f"Request Error : {response.status_code}--{main_url}page={page_number}")
                except:
                    response = requests.get('https://api.scraperapi.com/', params=payload_25)
                    if response.status_code == 200:
                        break
                    logging.debug(f"Request Error : {response.status_code}--{main_url}page={page_number}", exc_info=True)
            except:
                pass
        
        print(response)

        soup = BeautifulSoup(response, 'html.parser')

        find_product_urls = soup.find_all('a',{"class":"product-row__link"})
        if len(find_product_urls) == 0:
            break

        for products_urls in find_product_urls:
            products_urls_list.append(products_urls['href'])

        page_number += 1

    return products_urls_list


def fetch_data(url):

    payload_10 = { 'api_key': '1d29ea70daa804f1eae77f4a84e29b3f', 'url': url, 'premium': 'true' }
    payload_25 = { 'api_key': '1d29ea70daa804f1eae77f4a84e29b3f', 'url': url, 'render': 'true', 'premium': 'true' }
    
    while True:
        try:
            response = requests.get('https://api.scraperapi.com/', params=payload_10)
            if response.status_code == 200:
                break
            logging.debug(f"Request Error : {response.status_code}--{url}")
            try:
                response = requests.get('https://api.scraperapi.com/', params=payload_10)
                if response.status_code == 200:
                    break
                logging.debug(f"Request Error : {response.status_code}--{url}")
            except:
                response = requests.get('https://api.scraperapi.com/', params=payload_25)
                if response.status_code == 200:
                    break
                logging.debug(f"Request Error : {response.status_code}--{url}", exc_info=True)
        except:
            pass

    print(response)

    soup = BeautifulSoup(response.text, 'html.parser')
    try:
        title = " ".join(soup.find("h1", {'class':"product__title"}).text.replace("\n", "").strip().split())
    except:
        title = ""


    images_lst = []
    try:
        find_image = soup.find_all("li", {"class":"splide__slide product__thumbnail-slider-item is-active is-visible"})
        for images in find_image:
            img_src = images.find("img")['src']
            images_lst.append(img_src)
    except:
        pass

    try:
        price = soup.find("div",{'class':"product__price-container"}).text.replace("€","").strip()
    except:
        price = ""

    try:
        check_stock = soup.find("span",{"class":"product__stock in-stock"}).text.strip()
    except:
        check_stock = ""

    attribute_list = []
    try:
        product_attribute = soup.find("ul",{"class":"product__attributes-list"}).find_all("li")
        for attribute in product_attribute:
            attribute_list.append(' '.join(attribute.text.replace('\n', '').strip().split()))
    except:
        pass


    strong_points_list = []
    try:
        strong_points = soup.find("ul", {"class":"strength-points__list"}).find_all("li")
        for points in strong_points:
            strong_points_list.append(' '.join(points.text.replace('\n', '').strip().split()))
    except:
        pass

    technical_characteristics_list = []
    try:    
        technical_characteristics = soup.find("div",{"id":"product-technical-infos"}).find('tbody').find_all("tr")
        for technical in technical_characteristics:
            technical_key = technical.find('th').text.strip()
            technical_value = ' '.join(technical.find("td").text.strip().split())
            technical_characteristics_list.append({technical_key:technical_value})
    except:
        pass

    try:
        description = soup.find("div",{"id":"description"}).text.strip()
    except:
        description = ""

    data_payload = {
        "url": url,
        "title": title,
        "price":price,
        "image":images_lst,
        "stock": check_stock,
        "strong_points":strong_points_list,
        "attributes":attribute_list,
        "technical_characteristics":technical_characteristics_list,
        "description":description
    }

    data_list.append(data_payload)
    with open("allponeus_data.json", 'w', encoding='utf-8') as j:
        json.dump(data_list, j, indent=4)


if __name__ == "__main__": 

    data_list = []

    main_url = "https://www.allopneus.com/liste/pneu-auto?saison%5B%5D=4seasons&saison%5B%5D=ete&saison%5B%5D=hiver&"
    product_urls = pagination(main_url)
    for url in product_urls:
        fetch_data(url)

    flatten_json()

    df = pd.read_csv("allponeus_data.csv")
    df.to_excel("allponeus_data.xlsx", index=False)

