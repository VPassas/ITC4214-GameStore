README - Game Store (ITC4214 Final Project)

Here I will be explaining the harder to conceive parts of my code. I will also be explaining stuff regarding 
how the website flows to each stage. Specifically parts that are harder to understand just by navigating with
each account

For credentials and URLS, credentials.txt can be found on the Blackboard submission
For requirements, you can navigate to requirements.txt on this directory

HOW AN ORDER GOES FROM "PENDING" TO "PAID"
When you press "Place order" at checkout, we first create the order as "pending" and save
its items. Then:
 - if the Stripe keys are set, we send the user to Stripe's test payment page. When you come back after
   paying, we double check with Stripe that the payment actually went through and only then
   switch the order to "paid" (and reduce the stock and empty the cart).
 - if there are no Stripe keys (e.g. running it locally without them), we skip Stripe and just
   mark it "paid" (a simulated payment) so the site still works.
So almost every order you see will be "paid". An order only stays "pending" if someone starts a
Stripe payment and then cancels it. The owner can also change an order's status by hand in the
Django admin.


TESTING THE PAYMENT (STRIPE TEST MODE)
The site uses Stripe in TEST mode so no actual transactions take place. To pay you can use Stripe's test
card: 4242 4242 4242 4242 , any future expiry date, any 3 digit CVC, any postcode.
The Stripe secret key is in an environment variable on the server, not in the repo.


THE FOUR ROLES AND HOW TO TEST THEM
 - Owner: a Django superuser (the "admin" account). Only the owner can open Django's built in
   admin at /admin/.
 - Employee: a normal user who is in the "Employees" group. Employees cannot open /admin/.
   Instead they use my own "Store Admin" panel (the link shows in the navbar for them) to add,
   edit and delete games. An employee can only edit the games they created and not another employee's.
 - Customer: a normal logged in user with no group.
 - Guest: not logged in.
The logins are in credentials.txt
All the role logis is in store/roles.py so we do not repeat them everywhere.


WHY THE ERROR PAGES LOOK DIFFERENT LOCALLY
I made my own 404/403/500 pages in order to avoid Django yellow error pages that leak info.
Django only shows them when DEBUG is False (therefore in the live server, not locally). 
When you run it locally with DEBUG True, Django shows its yellow developer error page instead. 
So a bad URL on the live site gives the custom error pages.


AJAX
 - the star rating and the like button on a game page (store/static/store/game_detail.js)
 - the search dropdown that shows games as you type in the navbar (static/js/live_search.js)
The matching server endpoints (rate, toggle_like, search_suggestions) return JSON instead of a
whole page.


THE CART AND "RECENTLY VIEWED" ARE TIED TO THE SESSION
The web forgets things between page loads, so we keep the cart and the recently viewed list in
the session (per visitor storage on the server on a cookie). The cart is a
dictionary of {game id: quantity}. Because the session is stored in the database, a cart even
survives a server restart.


SUB-CATEGORIES ARE ONE TABLE
A Category can point to another Category as its "parent". Top-level categories have no parent
sub-categories point to theirs. This way one table holds both levels and browsing a top
category shows the games of all its sub-categories.


ORDERS KEEP A COPY OF WHAT WAS BOUGHT
An order is split into two models: the Order (who, address, totals) and OrderItem (one row per
game). Each OrderItem copies the game's title and price at the moment of purchase. So even if we
later rename a game, change its price, or delete it, old receipts still show what was actually
bought.


NO REPEATED CODE
Logic that is needed in more than one place is written once and reused:
 - store/cart.py               - all the cart logic
 - store/roles.py              - all the role checks
 - store/recommend.py          - the recommendations
 - GameSearchForm.filter_queryset - the search filtering is used by both the search page and the admin panel
 - BootstrapFormMixin          - adds Bootstrap styling to every form in one place


SECURITY
 - every form that changes something is a POST with a CSRF token
 - Django automatically escapes text in templates, so users cannot inject scripts
 - all database queries go through Django's ORM which stops SQL injection
 - the admin panel's column sorting only allows a fixed list of columns so nobody can sort by a made up field from the URL
 - secrets (the Django secret key and the Stripe keys) are read from environment variables and never committed


HOW IT IS DEPLOYED
The live site runs in a Docker container on a VPS. Inside the container, gunicorn runs the app
(instead of the development runserver) and WhiteNoise serves the CSS/JS. Settings like DEBUG and
the keys come from environment variables, so the exact same code runs locally and on the server.
Uploaded game images are served through a special URL rule, because Django's helper for
serving them only works when DEBUG is True.


THE EXTRA PYTHON FILES WE MADE
When I first created an app, Django built some python files by itself (models.py, views.py, admin.py,
apps.py, settings.py, the project's urls.py). The files below are ones I added by myself because
the features needed them:
 - store/urls.py, accounts/urls.py, pages/urls.py - each app's own list of URLs. I added them and included them from the main urls.py.

 - store/forms.py, accounts/forms.py, pages/forms.py - the sites forms (GameForm, GameSearchForm,
   CheckoutForm / ProfileForm, RegisterForm, the login form / ContactForm).

 - store/context_processors.py - functions that share data (the categories, the cart count,
   the role flags) into every template, so the navbar always has them without every view passing them.

 - store/cart.py - all the shopping cart functionality is there in order to avoid repeating code.

 - store/recommend.py - the "recommended for you" and "similar games" functionality.

 - store/roles.py - the role checks (is_owner, is_employee, can_edit_game).

 - store/staff_views.py - the views for our custom Store Admin panel which is separate from the normal customer views in views.py.

 - store/migrations/0004... - the only migration I filled by hand. Django auto writes migrations when we change a model, 
 but creating the "Employees" group is not a model change so I wrote that step myself.

SOME STUFF THAT I HAD TO LEARN WHILE DEVELOPING
 - Mixins (multiple inheritance): BootstrapFormMixin is a small class I added to the forms so
   they all get Bootstrap styling from one place instead of copy pasting it into each form.

 - A custom decorator: staff_required (in staff_views.py) wraps a view and checks the user's role
   before the view runs. Guests are sent to login, customers get a 403, staff pass through. It
   helped me avoid writing the same check at the top of every panel view.

 - Context processors: an easy way to update the navbar without touching every view.

 - The ORM instead of SQL: I never write actual SQL. annotate(Count(...)) counts likes per game for
   "popular", aggregate(Avg(...)) works out the average rating, and Q objects let us do OR searches
   (title OR description). Django turns all of it into actual SQL.

 - Self referencing foreign key: Category points at itself to make sub-categories.

 - Object level permission: an employee can only edit their own games and a user can only see
   their own orders. The order is looked up filtered by the logged in user so guessing another id just gives a 404.

 - Environment variables: DEBUG, the secret key and the Stripe keys are read from the environment,
   so the same code is safe both locally and on the server.



