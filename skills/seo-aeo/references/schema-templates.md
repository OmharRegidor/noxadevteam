# Schema Templates (JSON-LD)

Copy-ready JSON-LD templates for every vertical. Customise the placeholder values (marked with `[BRACKETS]`) for each client.

All schemas should be combined in a single `<script type="application/ld+json">` block using `@graph`. Place it just before `</body>` or at the end of `<head>`.

## Table of Contents

1. [Combined @graph Structure](#1-combined-graph-structure)
2. [LocalBusiness / Specific Business Types](#2-business-schemas)
3. [FAQPage](#3-faqpage)
4. [Service](#4-service)
5. [BreadcrumbList](#5-breadcrumblist)
6. [Review / AggregateRating](#6-review--aggregaterating)
7. [Product + Offer (E-commerce)](#7-product--offer)
8. [Restaurant + Menu](#8-restaurant--menu)
9. [Event](#9-event)
10. [Course (Education)](#10-course)
11. [Full Example by Vertical](#11-full-examples)

---

## 1. Combined @graph Structure

Always use `@graph` to combine multiple schemas on one page:

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Dentist",
      ...
    },
    {
      "@type": "FAQPage",
      ...
    },
    {
      "@type": "BreadcrumbList",
      ...
    }
  ]
}
```

---

## 2. Business Schemas

Use the most specific `@type` for the vertical. All business schemas share the same base properties.

### Base Template (customise @type per vertical)

```json
{
  "@type": "[BUSINESS_TYPE]",
  "@id": "[WEBSITE_URL]#business",
  "name": "[Business Name]",
  "description": "[1-2 sentence description with primary keyword]",
  "url": "[WEBSITE_URL]",
  "telephone": "[+COUNTRY_CODE PHONE]",
  "email": "[EMAIL]",
  "image": "[WEBSITE_URL]/images/[MAIN_IMAGE].jpg",
  "logo": {
    "@type": "ImageObject",
    "url": "[WEBSITE_URL]/images/logo.png"
  },
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "[Street Address]",
    "addressLocality": "[City/Area]",
    "postalCode": "[Postal Code]",
    "addressCountry": "[COUNTRY_CODE]"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": "[LAT]",
    "longitude": "[LNG]"
  },
  "openingHoursSpecification": [
    {
      "@type": "OpeningHoursSpecification",
      "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
      "opens": "09:00",
      "closes": "18:00"
    },
    {
      "@type": "OpeningHoursSpecification",
      "dayOfWeek": "Saturday",
      "opens": "09:00",
      "closes": "13:00"
    }
  ],
  "areaServed": [
    {
      "@type": "City",
      "name": "[City]"
    }
  ],
  "priceRange": "[PRICE_RANGE e.g. $$]",
  "sameAs": [
    "[FACEBOOK_URL]",
    "[INSTAGRAM_URL]",
    "[LINKEDIN_URL]",
    "[GOOGLE_BUSINESS_URL]"
  ]
}
```

### @type Quick Reference

| Vertical | @type |
|---|---|
| Dental | `Dentist` |
| Medical / Plastic Surgery | `MedicalBusiness` or `Physician` |
| Beauty Salon | `BeautySalon` |
| Spa / Medspa | `DaySpa` or `HealthAndBeautyBusiness` |
| Auto Repair / Detailing | `AutoRepair` |
| Home Renovation | `HomeAndConstructionBusiness` |
| Plumber / Electrician | `HomeAndConstructionBusiness` (with `additionalType`) |
| Restaurant / Cafe | `Restaurant` |
| Gym / Fitness | `HealthClub` or `SportsActivityLocation` |
| Real Estate Agent | `RealEstateAgent` |
| Tuition / Education | `EducationalOrganization` |
| Law / Accounting | `ProfessionalService` |
| Retail / E-commerce | `Store` |
| Vet / Pet Care | `VeterinaryCare` |
| Events / Entertainment | `EntertainmentBusiness` |
| Private Aviation | `LocalBusiness` (no specific type) |

---

## 3. FAQPage

Use whenever the page has an FAQ section. This is one of the highest-value schemas for rich snippets and AEO.

```json
{
  "@type": "FAQPage",
  "@id": "[WEBSITE_URL]#faq",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "[Question 1 text]",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "[Answer 1 text. 2-4 sentences. Include specific details, numbers, and timeframes.]"
      }
    },
    {
      "@type": "Question",
      "name": "[Question 2 text]",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "[Answer 2 text]"
      }
    },
    {
      "@type": "Question",
      "name": "[Question 3 text]",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "[Answer 3 text]"
      }
    }
  ]
}
```

### FAQ Content Rules

- Minimum 3 questions, recommended 5-8
- Questions should match actual search queries (use "How", "What", "How much", "How long")
- Answers should be 2-4 sentences, starting with a direct answer
- Include specific numbers, timeframes, and prices where possible
- The FAQ schema text should match the visible FAQ content on the page exactly

---

## 4. Service

Use when the page describes specific services.

```json
{
  "@type": "Service",
  "@id": "[WEBSITE_URL]#service-[slug]",
  "name": "[Service Name]",
  "description": "[1-2 sentence service description with keywords]",
  "provider": {
    "@id": "[WEBSITE_URL]#business"
  },
  "areaServed": {
    "@type": "City",
    "name": "[City]"
  },
  "serviceType": "[Service Category]",
  "offers": {
    "@type": "Offer",
    "price": "[STARTING_PRICE]",
    "priceCurrency": "[CURRENCY_CODE e.g. SGD]",
    "availability": "https://schema.org/InStock",
    "validFrom": "[YYYY-MM-DD]"
  }
}
```

For multiple services, include multiple Service objects in the `@graph` array. Link each to the business via `"provider": { "@id": "[URL]#business" }`.

---

## 5. BreadcrumbList

Include on every page. Even single-page sites benefit.

### Single-page site:
```json
{
  "@type": "BreadcrumbList",
  "@id": "[WEBSITE_URL]#breadcrumb",
  "itemListElement": [
    {
      "@type": "ListItem",
      "position": 1,
      "name": "Home",
      "item": "[WEBSITE_URL]"
    }
  ]
}
```

### Multi-page site:
```json
{
  "@type": "BreadcrumbList",
  "@id": "[WEBSITE_URL]/services/whitening#breadcrumb",
  "itemListElement": [
    {
      "@type": "ListItem",
      "position": 1,
      "name": "Home",
      "item": "[WEBSITE_URL]"
    },
    {
      "@type": "ListItem",
      "position": 2,
      "name": "Services",
      "item": "[WEBSITE_URL]/services"
    },
    {
      "@type": "ListItem",
      "position": 3,
      "name": "Teeth Whitening",
      "item": "[WEBSITE_URL]/services/whitening"
    }
  ]
}
```

---

## 6. Review / AggregateRating

Use when the page displays testimonials or reviews. Add as a nested property inside the business schema, not as a standalone item.

### AggregateRating (summary of multiple reviews):
```json
"aggregateRating": {
  "@type": "AggregateRating",
  "ratingValue": "[AVERAGE e.g. 4.9]",
  "bestRating": "5",
  "worstRating": "1",
  "ratingCount": "[TOTAL_REVIEWS e.g. 127]",
  "reviewCount": "[TOTAL_REVIEWS e.g. 127]"
}
```

### Individual Reviews (include 2-3 representative ones):
```json
"review": [
  {
    "@type": "Review",
    "author": {
      "@type": "Person",
      "name": "[Reviewer Name]"
    },
    "reviewRating": {
      "@type": "Rating",
      "ratingValue": "5",
      "bestRating": "5"
    },
    "reviewBody": "[Exact review text as displayed on the page]",
    "datePublished": "[YYYY-MM-DD]"
  }
]
```

**Important:** Only include reviews that are genuinely displayed on the page. Do not fabricate reviews for schema. Google penalises fake review markup.

---

## 7. Product + Offer

For e-commerce and retail pages.

```json
{
  "@type": "Product",
  "@id": "[WEBSITE_URL]/products/[slug]#product",
  "name": "[Product Name]",
  "description": "[Product description]",
  "image": "[WEBSITE_URL]/images/[product-image].jpg",
  "brand": {
    "@type": "Brand",
    "name": "[Brand Name]"
  },
  "sku": "[SKU]",
  "offers": {
    "@type": "Offer",
    "price": "[PRICE]",
    "priceCurrency": "[CURRENCY]",
    "availability": "https://schema.org/InStock",
    "url": "[PRODUCT_PAGE_URL]",
    "seller": {
      "@id": "[WEBSITE_URL]#business"
    }
  }
}
```

---

## 8. Restaurant + Menu

```json
{
  "@type": "Restaurant",
  "@id": "[WEBSITE_URL]#business",
  "name": "[Restaurant Name]",
  "servesCuisine": "[Cuisine Type e.g. Japanese, Italian]",
  "menu": "[WEBSITE_URL]/menu",
  "acceptsReservations": "True",
  "hasMenu": {
    "@type": "Menu",
    "name": "[Restaurant Name] Menu",
    "hasMenuSection": [
      {
        "@type": "MenuSection",
        "name": "Mains",
        "hasMenuItem": [
          {
            "@type": "MenuItem",
            "name": "[Dish Name]",
            "description": "[Short description]",
            "offers": {
              "@type": "Offer",
              "price": "[PRICE]",
              "priceCurrency": "[CURRENCY]"
            }
          }
        ]
      }
    ]
  }
}
```

---

## 9. Event

```json
{
  "@type": "Event",
  "@id": "[WEBSITE_URL]/events/[slug]#event",
  "name": "[Event Name]",
  "description": "[Event description]",
  "startDate": "[YYYY-MM-DDTHH:MM:SS+08:00]",
  "endDate": "[YYYY-MM-DDTHH:MM:SS+08:00]",
  "eventStatus": "https://schema.org/EventScheduled",
  "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
  "location": {
    "@type": "Place",
    "name": "[Venue Name]",
    "address": {
      "@type": "PostalAddress",
      "streetAddress": "[Address]",
      "addressLocality": "[City]",
      "postalCode": "[Code]",
      "addressCountry": "[Country]"
    }
  },
  "organizer": {
    "@id": "[WEBSITE_URL]#business"
  },
  "offers": {
    "@type": "Offer",
    "price": "[PRICE]",
    "priceCurrency": "[CURRENCY]",
    "availability": "https://schema.org/InStock",
    "url": "[TICKET_URL]"
  }
}
```

---

## 10. Course

For education and tuition centres.

```json
{
  "@type": "Course",
  "@id": "[WEBSITE_URL]/courses/[slug]#course",
  "name": "[Course Name]",
  "description": "[Course description with keywords]",
  "provider": {
    "@id": "[WEBSITE_URL]#business"
  },
  "courseCode": "[CODE if applicable]",
  "educationalLevel": "[Beginner/Intermediate/Advanced]",
  "teaches": "[What the student will learn]",
  "totalHistoricalEnrollment": "[NUMBER if available]",
  "offers": {
    "@type": "Offer",
    "price": "[PRICE]",
    "priceCurrency": "[CURRENCY]",
    "category": "Paid"
  }
}
```

---

## 11. Full Examples

### Dental Clinic (Full @graph)

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Dentist",
      "@id": "https://www.smiledental.sg#business",
      "name": "Smile Dental SG",
      "description": "Professional dental clinic in Orchard Road, Singapore. Specialising in teeth whitening, Invisalign, and cosmetic dentistry since 2012.",
      "url": "https://www.smiledental.sg",
      "telephone": "+65 8123 4567",
      "email": "hello@smiledental.sg",
      "image": "https://www.smiledental.sg/images/clinic-interior.jpg",
      "logo": {
        "@type": "ImageObject",
        "url": "https://www.smiledental.sg/images/logo.png"
      },
      "address": {
        "@type": "PostalAddress",
        "streetAddress": "391 Orchard Road, #05-12 Ngee Ann City",
        "addressLocality": "Singapore",
        "postalCode": "238872",
        "addressCountry": "SG"
      },
      "geo": {
        "@type": "GeoCoordinates",
        "latitude": "1.3021",
        "longitude": "103.8352"
      },
      "openingHoursSpecification": [
        {
          "@type": "OpeningHoursSpecification",
          "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
          "opens": "09:00",
          "closes": "18:00"
        },
        {
          "@type": "OpeningHoursSpecification",
          "dayOfWeek": "Saturday",
          "opens": "09:00",
          "closes": "13:00"
        }
      ],
      "areaServed": [
        { "@type": "City", "name": "Singapore" },
        { "@type": "AdministrativeArea", "name": "Orchard" }
      ],
      "priceRange": "$$",
      "aggregateRating": {
        "@type": "AggregateRating",
        "ratingValue": "4.9",
        "bestRating": "5",
        "ratingCount": "127"
      },
      "sameAs": [
        "https://www.facebook.com/smiledental",
        "https://www.instagram.com/smiledental"
      ]
    },
    {
      "@type": "FAQPage",
      "@id": "https://www.smiledental.sg#faq",
      "mainEntity": [
        {
          "@type": "Question",
          "name": "How much does teeth whitening cost in Singapore?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "Professional teeth whitening at Smile Dental starts from $299 for take-home trays and $499 for in-clinic laser whitening. Most patients see results of 3-8 shades lighter in a single 60-minute session."
          }
        },
        {
          "@type": "Question",
          "name": "Is teeth whitening safe?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "Yes, professional teeth whitening is safe when performed by a qualified dentist. We use clinically tested whitening agents and protect your gums throughout the procedure. Temporary sensitivity may occur for 24-48 hours after treatment."
          }
        }
      ]
    },
    {
      "@type": "Service",
      "@id": "https://www.smiledental.sg#whitening",
      "name": "Teeth Whitening",
      "description": "Professional in-clinic and take-home teeth whitening treatments in Singapore.",
      "provider": { "@id": "https://www.smiledental.sg#business" },
      "serviceType": "Cosmetic Dentistry",
      "offers": {
        "@type": "Offer",
        "price": "299",
        "priceCurrency": "SGD"
      }
    },
    {
      "@type": "BreadcrumbList",
      "@id": "https://www.smiledental.sg#breadcrumb",
      "itemListElement": [
        {
          "@type": "ListItem",
          "position": 1,
          "name": "Home",
          "item": "https://www.smiledental.sg"
        }
      ]
    }
  ]
}
```

### Auto Detailing (Full @graph)

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "AutoRepair",
      "@id": "https://www.elitedetail.sg#business",
      "name": "Elite Auto Detail",
      "description": "Premium car detailing, paint protection film (PPF), and ceramic coating specialists in Singapore since 2016.",
      "url": "https://www.elitedetail.sg",
      "telephone": "+65 9876 5432",
      "image": "https://www.elitedetail.sg/images/workshop.jpg",
      "logo": {
        "@type": "ImageObject",
        "url": "https://www.elitedetail.sg/images/logo.png"
      },
      "address": {
        "@type": "PostalAddress",
        "streetAddress": "12 Kaki Bukit Road 4, #01-05",
        "addressLocality": "Singapore",
        "postalCode": "417807",
        "addressCountry": "SG"
      },
      "geo": {
        "@type": "GeoCoordinates",
        "latitude": "1.3362",
        "longitude": "103.9050"
      },
      "areaServed": { "@type": "City", "name": "Singapore" },
      "priceRange": "$$$",
      "aggregateRating": {
        "@type": "AggregateRating",
        "ratingValue": "4.8",
        "bestRating": "5",
        "ratingCount": "89"
      }
    },
    {
      "@type": "FAQPage",
      "@id": "https://www.elitedetail.sg#faq",
      "mainEntity": [
        {
          "@type": "Question",
          "name": "How long does paint protection film last?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "High-quality PPF from brands like XPEL and SunTek typically lasts 7-10 years with proper care. The film is self-healing, meaning minor scratches disappear with heat exposure. We offer a 10-year manufacturer warranty on all full-front PPF installations."
          }
        },
        {
          "@type": "Question",
          "name": "What is the difference between PPF and ceramic coating?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "PPF is a physical film that protects against stone chips, scratches, and chemical damage. Ceramic coating is a liquid polymer that bonds to paint, providing hydrophobic properties and UV protection. PPF offers superior physical protection while ceramic coating enhances gloss and makes maintenance easier. Many clients choose both for maximum protection."
          }
        }
      ]
    },
    {
      "@type": "BreadcrumbList",
      "@id": "https://www.elitedetail.sg#breadcrumb",
      "itemListElement": [
        {
          "@type": "ListItem",
          "position": 1,
          "name": "Home",
          "item": "https://www.elitedetail.sg"
        }
      ]
    }
  ]
}
```
