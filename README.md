# The Trans Standard Sizing Project
## Useful links, site map, and how to download files from github

### Follow the project
Most of these are just my personal accounts (@dkettchen). Coven is my fashion-dedicated tumblr side blog.
- Tumblr 
    - [coven](https://renzoller-coven.tumblr.com/)
    - [dkettchen](https://dkettchen.tumblr.com/) 
- [Instagram](https://www.instagram.com/dkettchen/)
- [Youtube](https://www.youtube.com/@DKettchen)
<!-- - [Bsky](https://bsky.app/profile/dkettchen.bsky.social) -->

Find us at events:
- [List of events 2027](events_2027.md)

Previous events:
- [List of events 2026](events_2026.md)

### Trans body measurements survey
- For trans people who have been 3+ years on HRT (see participation info for more details)
- Link to the survey: https://www.tinyurl.com/trans-standard-sizing
- [Copy of the participation info](body_measurements_survey/body_measurements_2026_participation_information_sheet.md)
- [Copy of the questionnaire](body_measurements_survey/body_measurements_2026_questionnaire.md)
- [Excel file with measurements list](body_measurements_survey/body_measurements_2026_survey_questions_and_measurements_list.xlsx) - there is a download button on github you can click in the top-right of the file page (see [below](README.md#downloading-files) for a screenshot)

We have now reached our minimum goal of 50 responses per direction, but the survey is still open, so we are now aiming for a stretch goal of 100 responses per direction. We are currently at: (last updated 15 Nov 2026):
- Transmascs &emsp; IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII | IIIII IIIII IIIII IIIII IIIII IIIII I (81) - (19 until stretch goal of 100)
- Transfemmes &nbsp; IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII IIIII | IIIII &nbsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;&emsp;(55) - (45 until stretch goal of 100)

### Site map
- [FAQ](faq.md)
- [Methodology doc](methodology.md)
- [Flyer](trans_standard_sizing_pride_sign%20without%20bleed.png)
- [Licensing info](license.md) (This project's data and results are published for free for anyone to use (with credit))
- [AI use info](machine_learning_policy.md) (This project uses no AI. If you want to use this data with or for any AI, read this first, as we have rules.)

### Results [WIP]
I have started processing the body measurement data. This is where you can find the resulting data files and diagrams. These files will be updated as more responses come in and I rerun the code.
- [Charts](code_folder/files/charts/)
- [Raw response data file (not cleaned or formatted yet)](code_folder/files/responses_19_october_2026.csv) [not live, just whatever the latest file was when I last downloaded it, eventually it'll be the full dataset when it's done!]
- [Cleaned responses in cm](code_folder/files/full_clean_response_data/cleaned_full_responses_in_cm.csv)
- [Cleaned responses in inch](code_folder/files/full_clean_response_data/cleaned_full_responses_in_inch.csv)
- We also have the same data separated by transition direction and certain sets of the questions in the [separated_data folder](code_folder/files/separated_data/)
- The processed data used for the diagrams can be found in the [processed_data folder](code_folder/files/processed_data/)
- The actual code can be found in the [code_folder](code_folder)

### Downloading files
You can download any file from github by clicking the download button in the top-right of the file page:
![A screenshot showing how to download files on github](other_stuff/downloading_github_files.png)

If you want to download the whole project folder, you can get a zip file of it here:

<img src="other_stuff/downloading_a_folder_from_github.png" alt="A screenshot showing how to download a whole repo on github as a zip file" width="500">

# Project Info
## The Trans Standard Sizing Project
<!-- project description -->

Fashion industry uses a set of standard measurements to draft and "grade" their sewing patterns for different sizes. This way most people are able to go to a store and find clothes that roughly fit them. These measurements were made based on prior anthropometry studies collecting the general population's body measurements, which means they are made with cis people's proportions in mind.

A lot of trans people struggle to find clothes that fit them off-the-rack, as medical transition has its limitations and trans proportions differ from those of cis people of the opposite birth sex. 

> Ex. Bones seal off after one's initial puberty, meaning even if you get HRT after that, things like your height or hip and shoulder width won't change anymore.

Existing sewing resources also heavily rely on these cis standard measurements, meaning even custom making clothes for trans people requires extensive fitting and pattern manipulation beyond most hobbyists' abilities.

However, most trans people did fit into their birth sex's sizes pre-transition, so trans proportions are no more inconsistent than cis ones. Current sewing resources and commercial sizing just weren't made for them!

If there were standard measurements that work for trans proportions, one could make standardised sizing that fits trans people as well as what cis people can expect from store-bought clothes.

> Ex. Getting a suit made-to-measure by a professional tailor is incredibly expensive, but if we had a ready-made pattern for a transmasc suit, any transmasc with sewing skills (or access to someone else's sewing skills) could make a suit that fits them as well as what cis men can buy at the store for essentially just material costs.

This will not only be useful to trans people and their loved ones making them clothes at home, but also to anyone in fashion industry/clothing manufacturing who has (or could have) trans customers.

> Ex. I need high-vis at work, but don't fit standard issue. Ill-fitting PPE is not regulation-compliant, but our supplier who offers alterations has *literally given up* on my case due to how extensive the adjustment would need to be. In the end we had to dig up the text of the standards in question and I got permission to resew my PPE using my own patterns. With guidance and premade sewing resources other companies with trans employees could have an easier time with this in future.

> Ex. Custom-made suits are not financially viable for most people. Most services that offer this work off a (cis-sized) block pattern they alter as needed. If they had a transmasc-sized block on file, it would remove the need for pattern alteration beyond the amount their much cheaper alteration services are used to from cis customers.

> Ex. With free resources based on real data, queer and allied small businesses will be able to make ready-made clothes and patterns for trans and gender diverse customers without the need to fit on each individual, increasing their customer reach, reliability of fit, and amount of money they can make while serving their community.

### Goal of the project

The goal of this project is to make it easier to make clothing for trans people who struggle to find gender-appropriate clothes off-the-rack.

It will primarily involve:
- documenting the body measurements of post-transitional trans adults
- creating a table of trans standard measurements to grade trans-sized patterns to multiple sizes
- creating ready-made trans-sized patterns that fit trans people post-transition as well as their birth sex' cis standard sizing would've fit them pre-transition
    - a suit pattern for transmascs (jacket, shirt, trousers, ideally also a waistcoat)
    - a one piece pattern for transfemmes (maxi-dress / jumpsuit mix and match)
    - a bodice/torso block pattern for either direction
    - a trouser block pattern for either direction
- documenting other information about trans people's clothing issues, habits and preferences
- creating guidance on designing, styling, altering, and making clothes for trans and other gender diverse people

Ideally the results of this project will also be useful to:
- other textile crafts (ex. knit wear)
- other fields that use anthropometry data and currently lack trans data (ex. calculating chest volume in cardiovascular science)
- crossdressing cis people (who have the same bone fit issues as trans people)
- cis people with custom fit needs (ex. guidance on how to adjust PPE while staying regulation-compliant)

### Additional information

The scope of the project and its various parts is laid out in more detail in our [methodology document](methodology.md).

This project is **trans-led** and done with the express goal of improving trans people's quality of life.
All its **results** will be open access **published for free** for anyone to use. More information can be found in our [licensing document](license.md).

For any other questions, please check our [FAQ](faq.md).

## Who is running this project?
<!-- about me -->

Hi! My name is Ren Zoller (@dkettchen). I'm a gender non-conforming trans man based in Manchester, UK. 

I was a femme-presenting nonbinary for about a decade and only started successfully being able to pass as male as recently as 2024 (5+ years into medical transition). 
With misgendering suddenly no longer being unavoidable, I had to actually seriously engage with men's fashion for the first time in my life.

As someone who has been obsessed with fashion and had no problem buying clothes I wanted off-the-rack most of my life, switching to men's fashion exclusively has been a very frustrating process (albeit worthwhile due to the no more misgendering).

- Men's fashion follows different rules and shape language than women's (ex. men's pant waist is in a fully different spot than women's), so most of my previous garments are useless to it.

- I don't fit standard men's sizes, so I can't just go to the store and buy new items that fit me, even from the limited selection available there.

- And even as a self-taught seamster making my own clothes, most sewing resources only cover women's fashion. 
Men's specific resources are highly limited (men only wear business pants and suit jackets, right??) and their methods often aren't very robust outside of using cis standard measurements (my measurements will literally break their dang clown math whenever I try to follow supposedly "bespoke" drafting methods).

I know I'm by far not the only trans person with this problem. So many of us (transmasc or transfemme) struggle to find clothing in the right size and shape, and I know notably a lot of transmascs are put off by the perceived lack of options among men's fashion.

I want to make fashion more accessible and fun for us again (*without* every last one of us having to essentially become a fully-qualified tailor about it).
This research project will form the foundation for that.

In my day job I work as a data engineer at Metrolink, and am a degree apprentice in data analysis at Manchester Metropolitan University. I also have a background in art/visual storytelling and trans community work/LGBT+ awareness training.

## Acknowledgements

Special thanks to ~ for ~ :
- MMU's Rise "Making Great Community" Incubator 2026 - awarding this project seed funding and mentoring
- The MMU Library's Open Access Research Team - providing resources and workshops on research data management and Open Access research publishing that all students can access
- TransMasculine Advice & Support (TMSA) UK's private facebook groups and anyone who contributes to their top surgery albums - providing a good overview of the different scar shapes people get from double incision and insight into what keyhole/perioareolar results look like -> informing my illustrations and requested scar measurements in the survey
- Grid - measurement survey proof-reading and explaining peer review to me
- Laura - additional measurement survey proof-reading
- My lovely friends Sophie, Grid, Kaily, Cris, Laura, Leah, and Paulina - helping out with stalls and flyering at events! 
