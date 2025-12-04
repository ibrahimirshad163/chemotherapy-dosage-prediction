/**
 * Navbar Mobile Toggle Functionality
 * Handles responsive navbar toggle for mobile devices
 */

$(document).ready(function() {
  // Ensure navbar toggle works
  $('.navbar-toggler').on('click', function() {
    var target = $(this).data('target');
    if (!target) {
      // Fallback: try to find the collapse element
      target = $(this).closest('.navbar').find('.navbar-collapse');
    } else {
      target = $(target);
    }
    
    target.toggleClass('show');
    $(this).attr('aria-expanded', target.hasClass('show'));
    
    // Toggle active class on toggler button
    $(this).toggleClass('active');
  });

  // Close navbar when clicking outside
  $(document).on('click', function(event) {
    if (!$(event.target).closest('.navbar').length) {
      $('.navbar-collapse').removeClass('show');
      $('.navbar-toggler').attr('aria-expanded', 'false').removeClass('active');
    }
  });

  // Close navbar when clicking on a link
  $('.navbar-nav .nav-link').on('click', function() {
    $('.navbar-collapse').removeClass('show');
    $('.navbar-toggler').attr('aria-expanded', 'false').removeClass('active');
  });

  // Handle window resize
  $(window).on('resize', function() {
    if ($(window).width() > 991) {
      $('.navbar-collapse').removeClass('show');
      $('.navbar-toggler').attr('aria-expanded', 'false').removeClass('active');
    }
  });
});

